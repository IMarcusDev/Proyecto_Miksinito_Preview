"""Ruta de servicio a servicio para débito y liquidación de partidas."""

from datetime import datetime
from ipaddress import IPv4Address, IPv6Address
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.api.composicion import Auditoria, RelojDep, Unidad
from app.api.dependencias import requiere_servicio_interno
from app.application.billetera import CanjearFichas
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


class EntradaCanje(BaseModel):
    id_usuario: UUID
    id_canje: UUID
    cantidad_fichas: StrictInt = Field(ge=100)
    ip_origen: IPv4Address | IPv6Address


class ComprobanteCanje(BaseModel):
    id_transaccion: UUID
    cantidad_fichas: int
    valor_simulado: str
    saldo_regular: int
    fecha_transaccion: datetime


@router.post("/canjes", status_code=201)
async def canjear(
    datos: EntradaCanje, unidad: Unidad, auditoria: Auditoria, reloj: RelojDep
) -> ComprobanteCanje:
    canje = await CanjearFichas(unidad, auditoria, reloj).ejecutar(
        datos.id_usuario, datos.id_canje, datos.cantidad_fichas, str(datos.ip_origen)
    )
    return ComprobanteCanje(
        id_transaccion=canje.id_transaccion,
        cantidad_fichas=canje.monto_fichas,
        valor_simulado=f"{canje.valor_simulado:.2f}",
        saldo_regular=canje.saldo_resultante,
        fecha_transaccion=canje.fecha_transaccion,
    )
