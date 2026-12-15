"""Ruta de servicio a servicio para débito y liquidación de partidas."""

from ipaddress import IPv4Address, IPv6Address
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.api.composicion import Auditoria, RelojDep, Unidad
from app.api.dependencias import requiere_servicio_interno
from app.application.movimientos_juego import MovimientoJuego, RegistrarMovimientoJuego, SaldoJuego
from app.domain.billetera import TipoTransaccion

router = APIRouter(prefix="/interno/billetera", dependencies=[Depends(requiere_servicio_interno)])


class EntradaMovimiento(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_usuario: UUID
    id_partida: UUID
    tipo: Literal["apuesta", "premio", "devolucion"]
    monto: StrictInt = Field(gt=0, le=250_000)
    ip_origen: IPv4Address | IPv6Address


@router.post("/movimientos")
async def registrar_movimiento(
    datos: EntradaMovimiento, unidad: Unidad, auditoria: Auditoria, reloj: RelojDep
) -> SaldoJuego:
    return await RegistrarMovimientoJuego(unidad, auditoria, reloj).ejecutar(
        MovimientoJuego(
            datos.id_usuario,
            datos.id_partida,
            TipoTransaccion(datos.tipo),
            datos.monto,
            str(datos.ip_origen),
        )
    )
