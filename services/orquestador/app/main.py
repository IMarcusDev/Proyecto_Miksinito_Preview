"""Composición de la aplicación: routers, middlewares, manejo de errores y ciclo de vida."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.errores import registrar_manejadores_error
from app.api.estadisticas import router as router_estadisticas
from app.api.juegos import router as router_juegos
from app.api.salud import router as router_salud
from app.application.partidas import reconciliar_periodicamente
from app.infrastructure.bd import cerrar_motor
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import cerrar_cliente_http
from app.infrastructure.observabilidad import MiddlewareObservabilidad, configurar_logs

RUTAS_OPERACION = frozenset({"/salud", "/metricas"})


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
    tarea = asyncio.create_task(reconciliar_periodicamente())
    try:
        yield
    finally:
        tarea.cancel()
        with suppress(asyncio.CancelledError):
            await tarea
        await cerrar_cliente_http()
        await cerrar_motor()


def crear_aplicacion() -> FastAPI:
    configuracion = obtener_configuracion()
    configurar_logs(configuracion.nombre_servicio, configuracion.nivel_log)
    es_produccion = configuracion.entorno == "produccion"

    app = FastAPI(
        title="Orquestador de juegos (IOrquestadorJuegos)",
        version=configuracion.version,
        lifespan=ciclo_de_vida,
        docs_url=None if es_produccion else "/docs",
        redoc_url=None,
        openapi_url=None if es_produccion else "/openapi.json",
    )
    registrar_manejadores_error(app)
    app.include_router(router_salud)
    app.include_router(router_juegos)
    app.include_router(router_estadisticas)

    Instrumentator(excluded_handlers=list(RUTAS_OPERACION)).instrument(app).expose(
        app, endpoint="/metricas", include_in_schema=False
    )
    app.add_middleware(MiddlewareObservabilidad, rutas_silenciosas=RUTAS_OPERACION)
    return app


app = crear_aplicacion()
