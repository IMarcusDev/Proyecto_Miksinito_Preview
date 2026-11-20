"""SUP-03: el servicio simulado responde con cédulas de prueba conocidas."""

from datetime import date

import httpx
import pytest

from app.domain.registro_civil import verificar
from app.infrastructure.configuracion import obtener_configuracion


@pytest.mark.parametrize(
    ("cedula", "fecha", "coincide", "motivo"),
    [
        ("1712345675", date(2006, 5, 14), True, None),
        ("1734567892", date(1992, 6, 1), False, "FECHA_NO_COINCIDE"),
        ("1756789010", date(1985, 3, 20), True, None),
        ("0912345675", date(1995, 1, 1), True, None),
        ("1100000000", date(1995, 1, 1), False, "NO_ENCONTRADA"),
    ],
)
def test_catalogo_de_cedulas(cedula: str, fecha: date, coincide: bool, motivo: str | None) -> None:
    resultado = verificar(cedula, fecha)

    assert (resultado.coincide, resultado.motivo) == (coincide, motivo)


async def test_endpoint_de_verificacion(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.post(
        "/identidad/verificaciones",
        json={"cedula": "1712345675", "fecha_nacimiento": "2006-05-14"},
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {"coincide": True, "motivo": None}


async def test_cedula_sin_respuesta_tarda(
    cliente: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("RETARDO_SIN_RESPUESTA_SEGUNDOS", "0.01")
    obtener_configuracion.cache_clear()

    respuesta = await cliente.post(
        "/identidad/verificaciones",
        json={"cedula": "1745678902", "fecha_nacimiento": "1990-01-01"},
    )

    assert respuesta.json()["coincide"] is False


async def test_formato_invalido(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.post(
        "/identidad/verificaciones", json={"cedula": "abc", "fecha_nacimiento": "1990-01-01"}
    )

    assert respuesta.status_code == 422
