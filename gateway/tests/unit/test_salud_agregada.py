"""Pruebas de la salud agregada (/api/salud)."""

import httpx
import pytest
from fastapi import FastAPI

from app.api.proxy import obtener_caso_salud_agregada
from app.application.salud_agregada import ConsultarSaludAgregada, SaludServicio
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.proxy import ConsultorSaludHttp


def _servicios_falsos(solicitud: httpx.Request) -> httpx.Response:
    anfitrion = solicitud.url.host
    if anfitrion == "sano":
        return httpx.Response(
            200, json={"estado": "ok", "version": "0.0.1", "dependencias": {"bd": "ok"}}
        )
    if anfitrion == "degradado":
        return httpx.Response(
            503, json={"estado": "degradado", "version": "0.0.1", "dependencias": {"bd": "error"}}
        )
    if anfitrion == "invalido":
        return httpx.Response(200, text="<html>")
    raise httpx.ConnectError("sin respuesta")


@pytest.fixture
def consultor() -> ConsultorSaludHttp:
    return ConsultorSaludHttp(
        httpx.AsyncClient(transport=httpx.MockTransport(_servicios_falsos)), 1
    )


@pytest.mark.parametrize(
    ("anfitrion", "estado"),
    [("sano", "ok"), ("degradado", "degradado"), ("caido", "caido"), ("invalido", "caido")],
)
async def test_consultor_clasifica_el_estado(
    consultor: ConsultorSaludHttp, anfitrion: str, estado: str
) -> None:
    salud = await consultor.consultar(f"http://{anfitrion}:8000/")

    assert salud.estado == estado


async def test_consultor_informa_version_dependencias_y_latencia(
    consultor: ConsultorSaludHttp,
) -> None:
    salud = await consultor.consultar("http://sano:8000")

    assert salud.version == "0.0.1"
    assert salud.dependencias == {"bd": "ok"}
    assert salud.latencia_ms is not None


async def test_agregada_esta_degradada_si_un_servicio_falla(consultor: ConsultorSaludHttp) -> None:
    caso = ConsultarSaludAgregada(
        "0.0.1", {"ms-a": "http://sano", "ms-b": "http://caido"}, consultor
    )

    salud = await caso.ejecutar()

    assert salud.estado == "degradado"
    assert salud.servicios["ms-a"].estado == "ok"
    assert salud.servicios["ms-b"].estado == "caido"


class ConsultorFijo:
    def __init__(self, estado: str) -> None:
        self._estado = estado

    async def consultar(self, url_base: str) -> SaludServicio:
        return SaludServicio(estado=self._estado, version="0.0.1")  # type: ignore[arg-type]


@pytest.mark.parametrize(("estado", "estado_http"), [("ok", 200), ("caido", 503)])
async def test_endpoint_api_salud(
    app: FastAPI, cliente: httpx.AsyncClient, estado: str, estado_http: int
) -> None:
    urls = obtener_configuracion().urls_monitoreadas()
    app.dependency_overrides[obtener_caso_salud_agregada] = lambda: ConsultarSaludAgregada(
        "0.0.1", urls, ConsultorFijo(estado)
    )

    respuesta = await cliente.get("/api/salud")

    assert respuesta.status_code == estado_http
    cuerpo = respuesta.json()
    assert set(cuerpo["servicios"]) == {
        "ms-usuarios",
        "ms-orquestador",
        "ms-tragamonedas",
        "ms-ruleta",
        "ms-blackjack",
        "ms-auditoria",
        "ms-estadisticas",
        "mock-identidad",
    }


def test_caso_real_usa_los_servicios_monitoreados() -> None:
    caso = obtener_caso_salud_agregada()

    assert len(caso._urls) == 8
