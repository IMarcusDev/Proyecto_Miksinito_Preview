"""Agregados de partidas cerradas para ms-estadisticas."""

from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import Date, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencias import requiere_servicio_interno
from app.infrastructure.bd import obtener_sesion
from app.infrastructure.modelos import ConfiguracionJuego, Juego, Partida

router = APIRouter(dependencies=[Depends(requiere_servicio_interno)])


class PartidasDia(BaseModel):
    fecha: date
    juego: str
    partidas: int
    apostadas: int
    pagadas: int


@router.get("/interno/estadisticas")
async def estadisticas(
    desde: datetime,
    hasta: datetime,
    db: Annotated[AsyncSession, Depends(obtener_sesion)],
) -> list[PartidasDia]:
    dia = cast(func.timezone("America/Guayaquil", Partida.fecha_inicio), Date)
    filas = await db.execute(
        select(
            dia,
            Juego.nombre_juego,
            func.count(),
            func.sum(Partida.monto_apostado),
            func.sum(Partida.monto_premio),
        )
        .join(ConfiguracionJuego, ConfiguracionJuego.id_configuracion == Partida.id_configuracion)
        .join(Juego)
        .where(
            Partida.estado_partida == "cerrada",
            Partida.fecha_inicio >= desde,
            Partida.fecha_inicio < hasta,
        )
        .group_by(dia, Juego.nombre_juego)
        .order_by(dia, Juego.nombre_juego)
    )
    return [
        PartidasDia(fecha=fecha, juego=juego, partidas=partidas, apostadas=apuestas, pagadas=pagos)
        for fecha, juego, partidas, apuestas, pagos in filas
    ]
