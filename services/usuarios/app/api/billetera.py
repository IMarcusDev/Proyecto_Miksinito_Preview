"""Endpoints de la billetera del jugador: saldo, paquetes, compra (RF-05) y movimientos."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.api.composicion import Auditoria, IpOrigen, RelojDep, Unidad
from app.api.dependencias import requiere_roles
from app.application.billetera import (
    TAMANO_MAXIMO_PAGINA,
    ComprarPaquete,
    ConsultarMovimientos,
    ConsultarSaldo,
    ListarPaquetes,
)
from app.application.puertos import Billetera
from app.application.seguridad import UsuarioAutenticado
from app.domain.billetera import TipoFicha, TipoTransaccion

router = APIRouter(prefix="/billetera", tags=["billetera"])

Jugador = Annotated[UsuarioAutenticado, Depends(requiere_roles("jugador"))]


class SaldoRespuesta(BaseModel):
    saldo_regular: int
    saldo_promocional: int
    saldo_total: int
    compras_hoy: int
    limite_compras: int
    fecha_actualizacion: datetime

    @classmethod
    def de(cls, billetera: Billetera, compras_hoy: int, limite: int) -> "SaldoRespuesta":
        return cls(
            saldo_regular=billetera.saldo_regular,
            saldo_promocional=billetera.saldo_promocional,
            saldo_total=billetera.saldo_regular + billetera.saldo_promocional,
            compras_hoy=compras_hoy,
            limite_compras=limite,
            fecha_actualizacion=billetera.fecha_actualizacion,
        )


class PaqueteRespuesta(BaseModel):
    id_paquete: UUID
    cantidad_fichas: int
    precio_simulado: str


class CompraEntrada(BaseModel):
    id_paquete: UUID


class ComprobanteRespuesta(BaseModel):
    id_transaccion: UUID
    cantidad_fichas: int
    valor_simulado: str
    fecha_transaccion: datetime
    saldo: SaldoRespuesta


class MovimientoRespuesta(BaseModel):
    id_transaccion: UUID
    tipo_transaccion: TipoTransaccion
    tipo_ficha: TipoFicha
    monto_fichas: int
    valor_simulado: str | None
    saldo_resultante: int
    fecha_transaccion: datetime


class PaginaMovimientosRespuesta(BaseModel):
    total: int
    pagina: int
    tamano: int
    movimientos: list[MovimientoRespuesta]


@router.get("/saldo", response_model=SaldoRespuesta)
async def consultar_saldo(jugador: Jugador, unidad: Unidad, reloj: RelojDep) -> SaldoRespuesta:
    estado = await ConsultarSaldo(unidad, reloj).ejecutar(UUID(jugador.id_usuario))
    return SaldoRespuesta.de(estado.billetera, estado.compras_hoy, estado.limite_compras)


@router.get("/paquetes", response_model=list[PaqueteRespuesta])
async def listar_paquetes(_: Jugador, unidad: Unidad) -> list[PaqueteRespuesta]:
    return [
        PaqueteRespuesta(
            id_paquete=p.id_paquete,
            cantidad_fichas=p.cantidad_fichas,
            precio_simulado=f"{p.precio_simulado:.2f}",
        )
        for p in await ListarPaquetes(unidad).ejecutar()
    ]


@router.post("/compras", response_model=ComprobanteRespuesta, status_code=201)
async def comprar(
    cuerpo: CompraEntrada,
    jugador: Jugador,
    unidad: Unidad,
    auditoria: Auditoria,
    reloj: RelojDep,
    ip: IpOrigen,
) -> ComprobanteRespuesta:
    comprobante = await ComprarPaquete(unidad, auditoria, reloj).ejecutar(
        UUID(jugador.id_usuario), cuerpo.id_paquete, ip
    )
    transaccion = comprobante.transaccion
    return ComprobanteRespuesta(
        id_transaccion=transaccion.id_transaccion,
        cantidad_fichas=transaccion.monto_fichas,
        valor_simulado=f"{transaccion.valor_simulado:.2f}",
        fecha_transaccion=transaccion.fecha_transaccion,
        saldo=SaldoRespuesta.de(
            comprobante.billetera, comprobante.compras_hoy, comprobante.limite_compras
        ),
    )


@router.get("/movimientos", response_model=PaginaMovimientosRespuesta)
async def movimientos(
    jugador: Jugador,
    unidad: Unidad,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamano: Annotated[int, Query(ge=1, le=TAMANO_MAXIMO_PAGINA)] = 20,
) -> PaginaMovimientosRespuesta:
    resultado = await ConsultarMovimientos(unidad).ejecutar(
        UUID(jugador.id_usuario), pagina, tamano
    )
    return PaginaMovimientosRespuesta(
        total=resultado.total,
        pagina=pagina,
        tamano=tamano,
        movimientos=[
            MovimientoRespuesta(
                id_transaccion=t.id_transaccion,
                tipo_transaccion=t.tipo_transaccion,
                tipo_ficha=t.tipo_ficha,
                monto_fichas=t.monto_fichas,
                valor_simulado=f"{t.valor_simulado:.2f}" if t.valor_simulado is not None else None,
                saldo_resultante=t.saldo_resultante,
                fecha_transaccion=t.fecha_transaccion,
            )
            for t in resultado.movimientos
        ],
    )
