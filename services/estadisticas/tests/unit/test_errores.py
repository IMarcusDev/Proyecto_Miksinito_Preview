"""Pruebas del formato común de error."""

from collections.abc import Awaitable, Callable

import httpx
import pytest
from fastapi import FastAPI

from app.domain.errores import (
    ErrorConflicto,
    ErrorDominio,
    ErrorNoAutenticado,
    ErrorNoEncontrado,
    ErrorPermiso,
    ErrorReglaNegocio,
    ErrorServicioExterno,
    ErrorValidacion,
)


def _lanzador(error: ErrorDominio) -> Callable[[], Awaitable[None]]:
    async def lanzar() -> None:
        raise error

    return lanzar


@pytest.fixture
def app_con_rutas_de_prueba(app: FastAPI) -> FastAPI:
    errores: dict[str, ErrorDominio] = {
        "regla": ErrorReglaNegocio(
            "Alcanzaste tu límite diario de apuestas.",
            codigo="LIMITE_DIARIO_ALCANZADO",
            regla="RN-11",
        ),
        "validacion": ErrorValidacion("Cédula inválida."),
        "conflicto": ErrorConflicto("Cédula ya registrada.", regla="RN-03"),
        "no-encontrado": ErrorNoEncontrado("No existe."),
        "no-autenticado": ErrorNoAutenticado("Inicia sesión."),
        "permiso": ErrorPermiso("Sin permiso."),
        "externo": ErrorServicioExterno("Identidad no responde."),
        "base": ErrorDominio("Genérico."),
    }

    for nombre, error in errores.items():
        app.add_api_route(f"/prueba/{nombre}", _lanzador(error))

    async def con_parametro(cantidad: int) -> dict[str, int]:
        return {"cantidad": cantidad}

    async def inesperado() -> None:
        raise RuntimeError("fallo")

    app.add_api_route("/prueba/parametro", con_parametro)
    app.add_api_route("/prueba/inesperado", inesperado)
    return app


@pytest.mark.usefixtures("app_con_rutas_de_prueba")
@pytest.mark.parametrize(
    ("ruta", "estado_http", "codigo"),
    [
        ("regla", 422, "LIMITE_DIARIO_ALCANZADO"),
        ("validacion", 422, "DATOS_INVALIDOS"),
        ("conflicto", 409, "CONFLICTO"),
        ("no-encontrado", 404, "NO_ENCONTRADO"),
        ("no-autenticado", 401, "NO_AUTENTICADO"),
        ("permiso", 403, "PERMISO_DENEGADO"),
        ("externo", 503, "SERVICIO_NO_DISPONIBLE"),
        ("base", 400, "ERROR_DOMINIO"),
    ],
)
async def test_error_de_dominio_se_traduce_a_http(
    cliente: httpx.AsyncClient, ruta: str, estado_http: int, codigo: str
) -> None:
    respuesta = await cliente.get(f"/prueba/{ruta}")

    assert respuesta.status_code == estado_http
    assert respuesta.json()["codigo"] == codigo
    assert respuesta.json()["mensaje"]


@pytest.mark.usefixtures("app_con_rutas_de_prueba")
async def test_rechazo_por_regla_indica_la_regla(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/prueba/regla")

    assert respuesta.json() == {
        "codigo": "LIMITE_DIARIO_ALCANZADO",
        "mensaje": "Alcanzaste tu límite diario de apuestas.",
        "regla": "RN-11",
    }


async def test_ruta_inexistente_usa_formato_comun(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/no-existe")

    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "RUTA_NO_ENCONTRADA"


@pytest.mark.usefixtures("app_con_rutas_de_prueba")
async def test_validacion_de_entrada_lista_los_campos(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/prueba/parametro", params={"cantidad": "muchas"})

    assert respuesta.status_code == 422
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == "SOLICITUD_INVALIDA"
    assert cuerpo["detalles"][0]["campo"] == "query.cantidad"


@pytest.mark.usefixtures("app_con_rutas_de_prueba")
async def test_error_inesperado_no_filtra_detalles(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/prueba/inesperado")

    assert respuesta.status_code == 500
    assert respuesta.json()["codigo"] == "ERROR_INTERNO"
    assert "fallo" not in respuesta.text
