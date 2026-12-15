"""Consultas de juegos y del historial del jugador (HU-06)."""

from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencias import requiere_roles
from app.application.seguridad import UsuarioAutenticado
from app.infrastructure import consultas
from app.infrastructure.bd import obtener_sesion

router = APIRouter(prefix="/juegos", tags=["juegos"])
Jugador = Annotated[UsuarioAutenticado, Depends(requiere_roles("jugador"))]
Conexion = Annotated[AsyncSession, Depends(obtener_sesion)]


class JuegoRespuesta(BaseModel):
    id_juego: UUID
    nombre_juego: str
    tipo_juego: str
    habilitado: bool
    apuesta_minima: int
    apuesta_maxima: int


class PartidaHistorialRespuesta(BaseModel):
    nombre_juego: str
    id_partida: UUID
    id_configuracion: UUID
    estado_partida: str
    resultado: str | None
    monto_apostado: int
    monto_premio: int
    fecha_inicio: datetime
    fecha_cierre: datetime | None


@router.get("/catalogo")
async def consultar_catalogo(_: Jugador, db: Conexion) -> list[JuegoRespuesta]:
    return [
        JuegoRespuesta(
            id_juego=juego.id_juego,
            nombre_juego=juego.nombre_juego,
            tipo_juego=juego.tipo_juego,
            habilitado=juego.habilitado,
            apuesta_minima=config.apuesta_minima,
            apuesta_maxima=config.apuesta_maxima,
        )
        for juego, config in await consultas.catalogo(db, datetime.now(UTC))
    ]


@router.get("/historial")
async def consultar_historial(
    jugador: Jugador,
    db: Conexion,
    pagina: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
    tamano: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[PartidaHistorialRespuesta]:
    partidas = await consultas.historial(db, UUID(jugador.id_usuario), pagina, tamano)
    return [
        PartidaHistorialRespuesta(
            nombre_juego=juego,
            id_partida=partida.id_partida,
            id_configuracion=partida.id_configuracion,
            estado_partida=partida.estado_partida,
            resultado=partida.resultado,
            monto_apostado=partida.monto_apostado,
            monto_premio=partida.monto_premio,
            fecha_inicio=partida.fecha_inicio,
            fecha_cierre=partida.fecha_cierre,
        )
        for partida, juego in partidas
    ]
