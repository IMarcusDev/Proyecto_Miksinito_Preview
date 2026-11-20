"""Endpoint ``/salud``: liveness del proceso y estado de sus dependencias."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel

from app.api.dependencias import obtener_caso_salud
from app.application.salud import ConsultarSalud, EstadoDependencia

router = APIRouter(tags=["operación"])


class RespuestaSalud(BaseModel):
    """Esquema de ``/salud`` (ver contracts/comun/salud.schema.json)."""

    servicio: str
    version: str
    estado: Literal["ok", "degradado"]
    dependencias: dict[str, EstadoDependencia]


@router.get(
    "/salud",
    response_model=RespuestaSalud,
    responses={503: {"model": RespuestaSalud, "description": "Alguna dependencia falla"}},
)
async def consultar_salud(
    caso: Annotated[ConsultarSalud, Depends(obtener_caso_salud)], respuesta: Response
) -> RespuestaSalud:
    estado = await caso.ejecutar()
    if not estado.sano:
        respuesta.status_code = 503
    return RespuestaSalud(
        servicio=estado.servicio,
        version=estado.version,
        estado=estado.estado,
        dependencias=estado.dependencias,
    )
