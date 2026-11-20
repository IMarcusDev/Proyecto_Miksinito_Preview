"""Contrato común sobre el stack desplegado: cada servicio cumple ``salud.schema.json``.

Requiere ``docker compose -f docker-compose.test.yml up`` y ``PRUEBAS_INTEGRACION=1``.
"""

import json

import httpx
import pytest
from jsonschema import Draft202012Validator

from tests.entorno import RAIZ, requiere_stack

pytestmark = [pytest.mark.integracion, requiere_stack]

PUERTOS = {
    "gateway": 8000,
    "ms-usuarios": 8001,
    "ms-orquestador": 8002,
    "ms-tragamonedas": 8003,
    "ms-ruleta": 8004,
    "ms-blackjack": 8005,
    "ms-auditoria": 8006,
    "ms-estadisticas": 8007,
    "mock-identidad": 8009,
}


def _validador(nombre: str) -> Draft202012Validator:
    ruta = RAIZ / "contracts" / "comun" / nombre
    return Draft202012Validator(json.loads(ruta.read_text(encoding="utf-8")))


@pytest.mark.parametrize(("servicio", "puerto"), PUERTOS.items())
async def test_salud_y_error_cumplen_el_contrato(servicio: str, puerto: int) -> None:
    async with httpx.AsyncClient(base_url=f"http://localhost:{puerto}", timeout=5) as cliente:
        salud = await cliente.get("/salud")
        error = await cliente.get("/no-existe")
        metricas = await cliente.get("/metricas")

    assert salud.status_code == 200, salud.text
    assert salud.json()["servicio"] == servicio
    _validador("salud.schema.json").validate(salud.json())
    _validador("error.schema.json").validate(error.json())
    assert metricas.status_code == 200
