"""Configuración personal, consumo y pausa voluntaria (RF-07)."""

from dataclasses import asdict, replace
from datetime import datetime, timedelta
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, StrictInt

from app.api.billetera import Jugador
from app.api.composicion import Auditoria, IpOrigen, RelojDep, Unidad
from app.api.dependencias import requiere_servicio_interno
from app.application.billetera import _billetera_de
from app.application.puertos import EventoAuditoria, LimiteResponsable
from app.domain.billetera import inicio_del_dia_ecuador
from app.domain.errores import ErrorConflicto, ErrorValidacion

router = APIRouter(tags=["juego responsable"])
TipoLimite = Literal["compras_diarias", "apuesta_diaria", "tiempo_sesion"]
TIPOS: tuple[TipoLimite, ...] = ("compras_diarias", "apuesta_diaria", "tiempo_sesion")
DURACIONES = {"24h": timedelta(hours=24), "7d": timedelta(days=7), "30d": timedelta(days=30)}


class EstadoResponsable(BaseModel):
    limites: list[LimiteResponsable]
    pausa_hasta: datetime | None
    compras_hoy: int
    apostado_hoy: int
    reinicio_diario: datetime


class CambioLimite(BaseModel):
    valor: StrictInt


class PausaEntrada(BaseModel):
    duracion: Literal["24h", "7d", "30d"]


class PausaRespuesta(BaseModel):
    pausa_hasta: datetime


@router.get("/usuarios/juego-responsable")
async def consultar(jugador: Jugador, unidad: Unidad, reloj: RelojDep) -> EstadoResponsable:
    usuario, ahora = UUID(jugador.id_usuario), reloj()
    desde = inicio_del_dia_ecuador(ahora)
    async with unidad() as uow:
        billetera = await _billetera_de(uow, usuario)
        return EstadoResponsable(
            limites=[await uow.limites.consultar(usuario, tipo, ahora) for tipo in TIPOS],
            pausa_hasta=await uow.limites.pausa_hasta(usuario, ahora),
            compras_hoy=await uow.transacciones.contar_compras_desde(billetera.id_billetera, desde),
            apostado_hoy=await uow.transacciones.sumar_apuestas_regulares_desde(
                billetera.id_billetera, desde
            ),
            reinicio_diario=desde + timedelta(days=1),
        )


@router.get(
    "/interno/juego-responsable/{usuario}", dependencies=[Depends(requiere_servicio_interno)]
)
async def tiempo_sesion(usuario: UUID, unidad: Unidad, reloj: RelojDep) -> dict[str, int | bool]:
    async with unidad() as uow:
        ahora = reloj()
        return {
            "minutos": (await uow.limites.consultar(usuario, "tiempo_sesion", ahora)).vigente,
            "en_pausa": await uow.limites.en_pausa(usuario, ahora),
        }


@router.put("/usuarios/juego-responsable/limites/{tipo}")
async def cambiar_limite(
    tipo: TipoLimite,
    cuerpo: CambioLimite,
    jugador: Jugador,
    unidad: Unidad,
    reloj: RelojDep,
    auditoria: Auditoria,
    ip: IpOrigen,
) -> LimiteResponsable:
    usuario = UUID(jugador.id_usuario)
    async with unidad() as uow:
        await _billetera_de(uow, usuario, bloquear=True)
        ahora = reloj()
        anterior = await uow.limites.consultar(usuario, tipo, ahora)
        if not anterior.minimo <= cuerpo.valor <= anterior.maximo:
            raise ErrorValidacion(
                f"El límite debe estar entre {anterior.minimo} y {anterior.maximo}.", regla="RN-10"
            )
        if cuerpo.valor == anterior.pendiente:
            return anterior
        if cuerpo.valor > anterior.vigente:
            nuevo = replace(anterior, pendiente=cuerpo.valor, desde=ahora + timedelta(hours=24))
        else:
            nuevo = replace(anterior, vigente=cuerpo.valor, pendiente=None, desde=None)
        if nuevo != anterior:
            await uow.limites.cambiar(usuario, nuevo, ahora)
            await auditoria.publicar(
                EventoAuditoria(
                    "cambio_limite",
                    f"Cambio del límite {tipo}",
                    ip,
                    usuario,
                    datos_anteriores=_detalle(anterior),
                    datos_nuevos=_detalle(nuevo),
                )
            )
            await uow.confirmar()
        return nuevo


def _detalle(limite: LimiteResponsable) -> dict[str, object]:
    return {**asdict(limite), "desde": limite.desde.isoformat() if limite.desde else None}


@router.post("/usuarios/juego-responsable/pausas", status_code=201)
async def pausar(
    cuerpo: PausaEntrada,
    jugador: Jugador,
    unidad: Unidad,
    reloj: RelojDep,
    auditoria: Auditoria,
    ip: IpOrigen,
) -> PausaRespuesta:
    usuario = UUID(jugador.id_usuario)
    async with unidad() as uow:
        await _billetera_de(uow, usuario, bloquear=True)
        ahora = reloj()
        if await uow.limites.en_pausa(usuario, ahora):
            raise ErrorConflicto("Ya tienes una pausa activa.", codigo="CUENTA_EN_PAUSA")
        fin = ahora + DURACIONES[cuerpo.duracion]
        await uow.limites.iniciar_pausa(usuario, cuerpo.duracion, ahora, fin)
        await auditoria.publicar(
            EventoAuditoria(
                "pausa_cuenta",
                "Pausa voluntaria de juego",
                ip,
                usuario,
                datos_nuevos={
                    "duracion": cuerpo.duracion,
                    "desde": ahora.isoformat(),
                    "hasta": fin.isoformat(),
                },
            )
        )
        await uow.confirmar()
        return PausaRespuesta(pausa_hasta=fin)
