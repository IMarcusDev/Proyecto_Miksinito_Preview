"""El patrón Singleton aplica a la configuración, al cliente HTTP y al pool de la BD (ADR-005)."""

import httpx
import pytest
from fastapi import FastAPI

from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import (
    CABECERA_TOKEN_SERVICIO,
    _propagar_contexto,
    cerrar_cliente_http,
    obtener_cliente_http,
)
from app.infrastructure.observabilidad import id_solicitud_actual


def test_configuracion_es_unica_por_proceso() -> None:
    assert obtener_configuracion() is obtener_configuracion()


async def test_cliente_http_es_unico_y_se_cierra() -> None:
    cliente = obtener_cliente_http()

    assert obtener_cliente_http() is cliente
    await cerrar_cliente_http()
    assert cliente.is_closed
    assert obtener_cliente_http() is not cliente
    await cerrar_cliente_http()


async def test_cliente_http_propaga_id_de_solicitud_y_token_de_servicio(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TOKEN_SERVICIO", "token-interno")
    obtener_configuracion.cache_clear()
    token = id_solicitud_actual.set("solicitud-0002")
    peticion = httpx.Request("GET", "http://otro-servicio/salud")

    await _propagar_contexto(peticion)
    id_solicitud_actual.reset(token)

    assert peticion.headers["X-Request-ID"] == "solicitud-0002"
    assert peticion.headers[CABECERA_TOKEN_SERVICIO] == "token-interno"


async def test_ciclo_de_vida_libera_los_recursos(app: FastAPI) -> None:
    cliente = obtener_cliente_http()

    async with app.router.lifespan_context(app):
        pass

    assert cliente.is_closed
