"""Contrato común: ``/salud`` y el cuerpo de error cumplen los esquemas de ``contracts/comun``."""

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from jsonschema import Draft202012Validator

pytestmark = pytest.mark.contrato


def _esquema(nombre: str) -> dict[str, Any]:
    for carpeta in Path(__file__).resolve().parents:
        ruta = carpeta / "contracts" / "comun" / nombre
        if ruta.is_file():
            esquema: dict[str, Any] = json.loads(ruta.read_text(encoding="utf-8"))
            return esquema
    pytest.skip(f"No se encontró contracts/comun/{nombre}")


async def test_salud_cumple_el_contrato(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/salud")

    Draft202012Validator(_esquema("salud.schema.json")).validate(respuesta.json())


async def test_error_cumple_el_contrato(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/ruta-que-no-existe")

    Draft202012Validator(_esquema("error.schema.json")).validate(respuesta.json())


async def test_el_registro_de_eventos_acepta_el_contrato_de_iauditoria() -> None:
    """Los emisores validan su cuerpo contra este esquema; aquí, que el esquema y el modelo
    de entrada describan los mismos campos."""
    from app.api.eventos import RegistroEvento

    esquema = _esquema("../auditoria/registrar_evento.schema.json")

    assert set(esquema["properties"]) == set(RegistroEvento.model_fields)
    assert set(esquema["required"]) == {
        nombre for nombre, campo in RegistroEvento.model_fields.items() if campo.is_required()
    }
