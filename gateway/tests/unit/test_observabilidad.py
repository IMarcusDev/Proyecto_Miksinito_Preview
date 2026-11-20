"""Pruebas del X-Request-ID, los logs JSON y las métricas."""

import json
import logging

import httpx
import pytest

from app.infrastructure.observabilidad import (
    FormateadorJSON,
    configurar_logs,
    id_solicitud_actual,
    normalizar_id_solicitud,
)


async def test_genera_id_de_solicitud_si_no_llega(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/salud")

    assert len(respuesta.headers["X-Request-ID"]) == 32


async def test_conserva_el_id_de_solicitud_recibido(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/salud", headers={"X-Request-ID": "abc-12345678"})

    assert respuesta.headers["X-Request-ID"] == "abc-12345678"


@pytest.mark.parametrize("valor", [None, "", "corto", "<script>alert(1)</script>", "x" * 65])
def test_reemplaza_ids_ausentes_o_inseguros(valor: str | None) -> None:
    resultado = normalizar_id_solicitud(valor)

    assert resultado != valor
    assert len(resultado) == 32


def test_formateador_json_incluye_servicio_id_y_datos() -> None:
    token = id_solicitud_actual.set("solicitud-0001")
    registro = logging.LogRecord("prueba", logging.INFO, __file__, 1, "hola %s", ("mundo",), None)
    registro.datos = {"ruta": "/salud"}

    linea = json.loads(FormateadorJSON("servicio-x").format(registro))
    id_solicitud_actual.reset(token)

    assert linea["servicio"] == "servicio-x"
    assert linea["mensaje"] == "hola mundo"
    assert linea["id_solicitud"] == "solicitud-0001"
    assert linea["ruta"] == "/salud"


def test_formateador_json_incluye_la_excepcion() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        import sys

        registro = logging.LogRecord("p", logging.ERROR, __file__, 1, "fallo", (), sys.exc_info())

    linea = json.loads(FormateadorJSON("s").format(registro))

    assert "ValueError: boom" in linea["excepcion"]


def test_configurar_logs_usa_un_unico_manejador_json() -> None:
    configurar_logs("servicio-x", "debug")

    raiz = logging.getLogger()
    assert len(raiz.handlers) == 1
    assert isinstance(raiz.handlers[0].formatter, FormateadorJSON)
    assert raiz.level == logging.DEBUG
    assert logging.getLogger("uvicorn.access").propagate


async def test_expone_metricas_en_formato_prometheus(cliente: httpx.AsyncClient) -> None:
    await cliente.get("/salud")

    respuesta = await cliente.get("/metricas")

    assert respuesta.status_code == 200
    assert "python_info" in respuesta.text
