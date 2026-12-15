"""IVerificacionIdentidad simulada: POST /identidad/verificaciones."""

import asyncio
from datetime import date

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.domain.registro_civil import CEDULA_SIN_RESPUESTA, Motivo, verificar
from app.infrastructure.configuracion import obtener_configuracion

router = APIRouter(prefix="/identidad", tags=["identidad"])


class SolicitudVerificacion(BaseModel):
    cedula: str = Field(pattern=r"^\d{10}$")
    fecha_nacimiento: date


class RespuestaVerificacion(BaseModel):
    coincide: bool
    motivo: Motivo | None = None


@router.post("/verificaciones", response_model=RespuestaVerificacion)
async def verificar_identidad(solicitud: SolicitudVerificacion) -> RespuestaVerificacion:
    if solicitud.cedula == CEDULA_SIN_RESPUESTA:
        # Simula un Registro Civil caído: tarda más que el timeout de 10 s de ms-usuarios.
        await asyncio.sleep(obtener_configuracion().retardo_sin_respuesta_segundos)
    resultado = verificar(solicitud.cedula, solicitud.fecha_nacimiento)
    return RespuestaVerificacion(coincide=resultado.coincide, motivo=resultado.motivo)
