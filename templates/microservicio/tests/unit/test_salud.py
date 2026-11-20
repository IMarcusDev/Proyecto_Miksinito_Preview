"""Pruebas del caso de uso y del endpoint ``/salud``."""

import httpx
from fastapi import FastAPI

from app.api.dependencias import obtener_comprobadores
from app.application.salud import ConsultarSalud
from tests.conftest import ComprobadorFalso


async def test_salud_responde_200_con_dependencias_sanas(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/salud")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["servicio"] == "__NOMBRE_SERVICIO__"
    assert cuerpo["estado"] == "ok"
    assert cuerpo["dependencias"] == {"bd": "ok"}


async def test_salud_responde_503_si_una_dependencia_falla(
    app: FastAPI, cliente: httpx.AsyncClient
) -> None:
    app.dependency_overrides[obtener_comprobadores] = lambda: [ComprobadorFalso(sano=False)]

    respuesta = await cliente.get("/salud")

    assert respuesta.status_code == 503
    assert respuesta.json()["estado"] == "degradado"
    assert respuesta.json()["dependencias"] == {"bd": "error"}


async def test_consultar_salud_trata_una_excepcion_como_dependencia_caida() -> None:
    caso = ConsultarSalud(
        "servicio", "1.0.0", [ComprobadorFalso("bd", falla=True), ComprobadorFalso("cola")]
    )

    estado = await caso.ejecutar()

    assert estado.dependencias == {"bd": "error", "cola": "ok"}
    assert estado.estado == "degradado"


async def test_consultar_salud_sin_dependencias_esta_sano() -> None:
    estado = await ConsultarSalud("servicio", "1.0.0", []).ejecutar()

    assert estado.sano
    assert estado.estado == "ok"


def test_comprobadores_reales_corresponden_al_servicio() -> None:
    nombres = [comprobador.nombre for comprobador in obtener_comprobadores()]

    # <bd>
    assert nombres == ["bd"]
    # </bd>
    # <sin-bd>
    assert nombres == []
    # </sin-bd>
