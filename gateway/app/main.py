"""Composición de la aplicación: routers, middlewares, manejo de errores y ciclo de vida."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.errores import registrar_manejadores_error
from app.api.proxy import router as router_proxy
from app.api.salud import router as router_salud
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import cerrar_cliente_http
from app.infrastructure.observabilidad import MiddlewareObservabilidad, configurar_logs
from app.infrastructure.proxy import cerrar_cliente_proxy

RUTAS_OPERACION = frozenset({"/salud", "/metricas", "/api/salud"})


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
    yield
    await cerrar_cliente_http()
    await cerrar_cliente_proxy()


def crear_aplicacion() -> FastAPI:
    configuracion = obtener_configuracion()
    configurar_logs(configuracion.nombre_servicio, configuracion.nivel_log)
    es_produccion = configuracion.entorno == "produccion"

    app = FastAPI(
        title="API Gateway del Casino Virtual",
        version=configuracion.version,
        lifespan=ciclo_de_vida,
        docs_url=None if es_produccion else "/docs",
        redoc_url=None,
        openapi_url=None if es_produccion else "/openapi.json",
    )
    registrar_manejadores_error(app)
    app.include_router(router_salud)
    app.include_router(router_proxy)

    Instrumentator(excluded_handlers=list(RUTAS_OPERACION)).instrument(app).expose(
        app, endpoint="/metricas", include_in_schema=False
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=configuracion.lista_cors(),
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID", "Retry-After"],
        max_age=600,
    )
    app.add_middleware(MiddlewareObservabilidad, rutas_silenciosas=RUTAS_OPERACION)
    return app


app = crear_aplicacion()
