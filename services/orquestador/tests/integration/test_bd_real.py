"""Integración con PostgreSQL real: el servicio se conecta a su propia base.

Requiere el stack levantado (``docker compose up``) y ``PRUEBAS_INTEGRACION=1``.
"""

import os

import httpx
import pytest

from app.infrastructure.bd import ComprobadorBaseDatos, cerrar_motor, obtener_motor
from app.main import crear_aplicacion

pytestmark = [
    pytest.mark.integracion,
    pytest.mark.skipif(
        os.getenv("PRUEBAS_INTEGRACION") != "1", reason="requiere PRUEBAS_INTEGRACION=1"
    ),
]


async def test_conecta_con_su_base_de_datos() -> None:
    assert await ComprobadorBaseDatos(obtener_motor()).comprobar()
    await cerrar_motor()


async def test_salud_informa_la_base_de_datos_conectada() -> None:
    transporte = httpx.ASGITransport(app=crear_aplicacion())
    async with httpx.AsyncClient(transport=transporte, base_url="http://prueba") as cliente:
        respuesta = await cliente.get("/salud")
    await cerrar_motor()

    assert respuesta.status_code == 200
    assert respuesta.json()["dependencias"] == {"bd": "ok"}
