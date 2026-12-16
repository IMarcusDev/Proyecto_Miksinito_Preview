"""Consultas de juegos y del historial del jugador (HU-06)."""

import json
from datetime import UTC, datetime
from ipaddress import ip_address
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencias import requiere_roles
from app.application import partidas
from app.application.seguridad import UsuarioAutenticado
from app.infrastructure import consultas, juegos_http
from app.infrastructure.bd import obtener_sesion
from app.infrastructure.modelos import Partida, ReglaPago

router = APIRouter(prefix="/juegos", tags=["juegos"])
Jugador = Annotated[UsuarioAutenticado, Depends(requiere_roles("jugador"))]
Conexion = Annotated[AsyncSession, Depends(obtener_sesion)]


class PagoRespuesta(BaseModel):
    combinacion: str
    multiplicador: float
    descripcion: str | None


class JuegoRespuesta(BaseModel):
    id_juego: UUID
    nombre_juego: str
    tipo_juego: str
    habilitado: bool
    apuesta_minima: int
    apuesta_maxima: int
    pagos: list[PagoRespuesta]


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


class SesionRespuesta(BaseModel):
    id_sesion: UUID
    vence_en: datetime


class ApuestaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_partida: UUID
    id_sesion: UUID
    id_juego: UUID
    monto: StrictInt = Field(gt=0)
    apuestas: list[juegos_http.LineaApuesta] | None = Field(
        default=None, min_length=1, max_length=1000
    )


class LiquidacionApuesta(juegos_http.LineaApuesta):
    premio: int


class ApuestaRespuesta(BaseModel):
    id_partida: UUID
    estado_partida: str
    resultado: list[str] | None
    premio: int
    saldo: dict[str, int] | None
    apuestas: list[LiquidacionApuesta] | None = None
    mano: juegos_http.VistaBlackjack | None = None
    revision_mano: int = 0


class AccionBlackjackEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    accion: Literal["pedir", "plantarse", "abandonar"]
    revision: StrictInt = Field(ge=0)


@router.post("/sesiones")
async def iniciar_sesion(jugador: Jugador, db: Conexion) -> SesionRespuesta:
    sesion = await partidas.iniciar_sesion(db, UUID(jugador.id_usuario))
    return SesionRespuesta(
        id_sesion=sesion.id_sesion, vence_en=sesion.fecha_inicio + partidas.DURACION
    )


@router.delete("/sesiones/{id_sesion}", status_code=204)
async def cerrar_sesion(id_sesion: UUID, jugador: Jugador, db: Conexion) -> None:
    await partidas.cerrar_sesion(db, UUID(jugador.id_usuario), id_sesion)


@router.get("/sesiones/{id_sesion}/blackjack")
async def consultar_mano_activa(
    id_sesion: UUID, jugador: Jugador, db: Conexion
) -> ApuestaRespuesta | None:
    partida = await partidas.mano_activa(db, UUID(jugador.id_usuario), id_sesion)
    return _respuesta_partida(partida) if partida else None


@router.get("/partidas/{id_partida}")
async def consultar_partida(id_partida: UUID, jugador: Jugador, db: Conexion) -> ApuestaRespuesta:
    partida = await partidas.consultar_partida(db, UUID(jugador.id_usuario), id_partida)
    return _respuesta_partida(partida)


@router.post("/partidas/{id_partida}/acciones")
async def actuar_blackjack(
    id_partida: UUID,
    datos: AccionBlackjackEntrada,
    jugador: Jugador,
    db: Conexion,
) -> ApuestaRespuesta:
    partida = await partidas.actuar_blackjack(
        db, UUID(jugador.id_usuario), id_partida, datos.accion, datos.revision
    )
    return _respuesta_partida(partida)


@router.post("/apuestas")
async def registrar_apuesta(
    datos: ApuestaEntrada,
    jugador: Jugador,
    db: Conexion,
    solicitud: Request,
) -> ApuestaRespuesta:
    try:
        ip = str(ip_address(solicitud.client.host if solicitud.client else ""))
    except ValueError:
        # Valor de auditoría para una dirección de cliente ausente o inválida.
        ip = "0.0.0.0"  # noqa: S104  # nosec B104
    partida = await partidas.registrar_apuesta(
        db,
        UUID(jugador.id_usuario),
        datos.id_sesion,
        datos.id_juego,
        datos.id_partida,
        datos.monto,
        ip,
        datos.apuestas,
    )
    detalle = None
    if datos.apuestas:
        detalle = [
            LiquidacionApuesta(
                tipo=a.tipo_apuesta,
                seleccion=a.seleccion,
                monto=a.monto_apuesta,
                premio=a.monto_pago,
            )
            for a in await partidas.consultar_apuestas(db, datos.id_partida)
        ]
    return _respuesta_partida(partida, detalle)


def _respuesta_partida(
    partida: Partida, detalle: list[LiquidacionApuesta] | None = None
) -> ApuestaRespuesta:
    return ApuestaRespuesta(
        id_partida=partida.id_partida,
        estado_partida=partida.estado_partida,
        resultado=json.loads(partida.resultado) if partida.resultado else None,
        premio=partida.monto_premio,
        saldo=partida.saldo_final,
        apuestas=detalle,
        mano=juegos_http.VistaBlackjack.model_validate(partida.mano_publica)
        if partida.mano_publica
        else None,
        revision_mano=partida.revision_mano,
    )


@router.get("/catalogo")
async def consultar_catalogo(_: Jugador, db: Conexion) -> list[JuegoRespuesta]:
    juegos = await consultas.catalogo(db, datetime.now(UTC))
    reglas = list(
        await db.scalars(
            select(ReglaPago)
            .where(
                ReglaPago.id_configuracion.in_([config.id_configuracion for _, config in juegos]),
            )
            .order_by(ReglaPago.multiplicador.desc(), ReglaPago.combinacion)
        )
    )
    return [
        JuegoRespuesta(
            id_juego=juego.id_juego,
            nombre_juego=juego.nombre_juego,
            tipo_juego=juego.tipo_juego,
            habilitado=juego.habilitado,
            apuesta_minima=config.apuesta_minima,
            apuesta_maxima=config.apuesta_maxima,
            pagos=[
                PagoRespuesta(
                    combinacion=pago.combinacion,
                    multiplicador=float(pago.multiplicador),
                    descripcion=pago.descripcion_regla,
                )
                for pago in reglas
                if pago.id_configuracion == config.id_configuracion
            ],
        )
        for juego, config in juegos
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
