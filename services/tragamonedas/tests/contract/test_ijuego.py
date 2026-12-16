import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from jsonschema import Draft202012Validator

from app.api import juego
from app.infrastructure.configuracion import obtener_configuracion

pytestmark = pytest.mark.contrato


def _esquema(nombre: str) -> dict[str, Any]:
    ruta = Path(__file__).resolve().parents[4] / "contracts" / "juego" / nombre
    esquema: dict[str, Any] = json.loads(ruta.read_text(encoding="utf-8"))
    return esquema


async def test_resolver_respeta_contrato_y_autenticacion_interna(
    cliente: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TOKEN_SERVICIO", "token-local-de-pruebas")
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(juego, "generar_resultado", lambda: ("7", "7", "7"))
    ruta = "/interno/juego/resolver"
    solicitud = {"monto": 50, "minimo": 10, "maximo": 500, "version": 1, "pagos": {"7-7-7": 50}}
    Draft202012Validator(_esquema("resolver_apuesta.schema.json")).validate(solicitud)
    assert (await cliente.post(ruta, json=solicitud)).status_code == 403
    cabecera = {"X-Token-Servicio": "token-local-de-pruebas"}
    respuesta = await cliente.post(ruta, json=solicitud, headers=cabecera)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"resultado": ["7", "7", "7"], "premio": 2500}
    Draft202012Validator(_esquema("resultado_apuesta.schema.json")).validate(respuesta.json())
    assert (
        await cliente.post(ruta, json=solicitud | {"monto": 501}, headers=cabecera)
    ).status_code == 422
