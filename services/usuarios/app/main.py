"""Composición de la aplicación: routers, middlewares, manejo de errores y ciclo de vida."""

import asyncio
import contextlib
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.administracion import router as router_administracion
from app.api.billetera import router as router_billetera
from app.api.composicion import (
    obtener_auditoria,
    obtener_cifrador,
    obtener_correo,
    obtener_identidad,
    obtener_reloj,
    obtener_unidad,
)
from app.api.cuentas import router as router_cuentas
from app.api.errores import registrar_manejadores_error
from app.api.juego_responsable import router as router_responsable
from app.api.movimientos_juego import router as router_movimientos
from app.api.salud import router as router_salud
from app.application.cuentas import Dependencias, ReintentarVerificaciones
from app.infrastructure.bd import cerrar_motor
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import cerrar_cliente_http
from app.infrastructure.observabilidad import MiddlewareObservabilidad, configurar_logs

RUTAS_OPERACION = frozenset({"/salud", "/metricas"})


_registro = logging.getLogger(__name__)


async def reintentar_verificaciones_periodicamente(intervalo: float) -> None:
    """RF-02: las cuentas pendientes de verificación se reintentan en segundo plano."""
    while True:
        await asyncio.sleep(intervalo)
        try:
            dependencias = Dependencias(
                await obtener_unidad(),
                await obtener_auditoria(),
                obtener_cifrador(),
                obtener_correo(),
                await obtener_reloj(),
            )
            resueltas = await ReintentarVerificaciones(dependencias, obtener_identidad()).ejecutar()
            if resueltas:
                _registro.info("verificaciones diferidas resueltas: %s", resueltas)
        except Exception:
            _registro.exception("falló el reintento de verificaciones pendientes")


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
    intervalo = obtener_configuracion().intervalo_reintento_verificacion_segundos
    tarea = asyncio.create_task(reintentar_verificaciones_periodicamente(intervalo))
    yield
    tarea.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await tarea
    await cerrar_cliente_http()
    await cerrar_motor()


def crear_aplicacion() -> FastAPI:
    configuracion = obtener_configuracion()
    configurar_logs(configuracion.nombre_servicio, configuracion.nivel_log)
    es_produccion = configuracion.entorno == "produccion"

    app = FastAPI(
        title="Usuarios y billetera (IUsuarios)",
        version=configuracion.version,
        lifespan=ciclo_de_vida,
        docs_url=None if es_produccion else "/docs",
        redoc_url=None,
        openapi_url=None if es_produccion else "/openapi.json",
    )
    registrar_manejadores_error(app)
    app.include_router(router_salud)
    app.include_router(router_cuentas)
    app.include_router(router_billetera)
    app.include_router(router_movimientos)
    app.include_router(router_responsable)
    app.include_router(router_administracion)

    Instrumentator(excluded_handlers=list(RUTAS_OPERACION)).instrument(app).expose(
        app, endpoint="/metricas", include_in_schema=False
    )
    app.add_middleware(MiddlewareObservabilidad, rutas_silenciosas=RUTAS_OPERACION)
    return app


app = crear_aplicacion()
