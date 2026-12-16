"""Consultas de juegos y del historial del jugador (HU-06)."""

import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from ipaddress import ip_address
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencias import requiere_roles
from app.application import partidas
from app.application.seguridad import UsuarioAutenticado
from app.domain.errores import ErrorConflicto, ErrorNoEncontrado, ErrorReglaNegocio
from app.infrastructure import consultas, juegos_http
from app.infrastructure.bd import obtener_sesion, obtener_sesion_apuesta
from app.infrastructure.modelos import ConfiguracionJuego, Juego, Partida, ReglaPago

router = APIRouter(prefix="/juegos", tags=["juegos"])
Jugador = Annotated[UsuarioAutenticado, Depends(requiere_roles("jugador"))]
Administrador = Annotated[UsuarioAutenticado, Depends(requiere_roles("administrador"))]
Conexion = Annotated[AsyncSession, Depends(obtener_sesion)]
ConexionApuesta = Annotated[AsyncSession, Depends(obtener_sesion_apuesta)]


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
    version: int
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


class CanjeEntrada(BaseModel):
    id_canje: UUID
    cantidad_fichas: StrictInt = Field(ge=100)


def _ip_origen(solicitud: Request) -> str:
    try:
        return str(ip_address(solicitud.client.host if solicitud.client else ""))
    except ValueError:
        return "0.0.0.0"  # noqa: S104  # nosec B104


@router.post("/canjes", status_code=201)
async def canjear(
    datos: CanjeEntrada, jugador: Jugador, db: Conexion, solicitud: Request
) -> juegos_http.ComprobanteCanje:
    return await partidas.canjear(
        db, UUID(jugador.id_usuario), datos.id_canje, datos.cantidad_fichas, _ip_origen(solicitud)
    )


@router.post("/sesiones")
async def iniciar_sesion(jugador: Jugador, db: Conexion) -> SesionRespuesta:
    usuario = UUID(jugador.id_usuario)
    limites = await juegos_http.limites_sesion(usuario)
    if limites.en_pausa:
        raise ErrorReglaNegocio("Tu cuenta está en pausa.", codigo="CUENTA_EN_PAUSA", regla="RN-13")
    duracion = timedelta(minutes=limites.minutos)
    sesion = await partidas.iniciar_sesion(db, usuario, duracion)
    return SesionRespuesta(id_sesion=sesion.id_sesion, vence_en=sesion.fecha_inicio + duracion)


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
    db: ConexionApuesta,
    solicitud: Request,
) -> ApuestaRespuesta:
    partida = await partidas.registrar_apuesta(
        db,
        UUID(jugador.id_usuario),
        datos.id_sesion,
        datos.id_juego,
        datos.id_partida,
        datos.monto,
        _ip_origen(solicitud),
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
async def consultar_catalogo(
    _: Annotated[UsuarioAutenticado, Depends(requiere_roles("jugador", "administrador"))],
    db: Conexion,
) -> list[JuegoRespuesta]:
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
            version=config.version_config,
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


Multiplicador = Annotated[Decimal, Field(gt=0, le=50, decimal_places=2)]


class ConfiguracionEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: StrictInt = Field(gt=0)
    habilitado: bool
    apuesta_minima: StrictInt = Field(ge=1, le=5000)
    apuesta_maxima: StrictInt = Field(ge=1, le=5000)
    pagos: dict[str, Multiplicador]


@router.put("/configuracion/{id_juego}")
async def configurar(
    id_juego: UUID,
    datos: ConfiguracionEntrada,
    admin: Administrador,
    db: Conexion,
    solicitud: Request,
) -> dict[str, int]:
    if datos.apuesta_minima >= datos.apuesta_maxima:
        raise ErrorReglaNegocio("La apuesta mínima debe ser menor que la máxima.", regla="RN-18")
    async with db.begin():
        juego = await db.get(Juego, id_juego, with_for_update=True)
        if juego is None:
            raise ErrorNoEncontrado("El juego no existe.")
        anterior = await db.scalar(
            select(ConfiguracionJuego).where(
                ConfiguracionJuego.id_juego == id_juego, ConfiguracionJuego.vigente
            )
        )
        if anterior is None or anterior.version_config != datos.version:
            raise ErrorConflicto("La configuración cambió. Recarga el catálogo.")
        reglas = list(
            await db.scalars(
                select(ReglaPago).where(ReglaPago.id_configuracion == anterior.id_configuracion)
            )
        )
        if datos.pagos.keys() != {regla.combinacion for regla in reglas}:
            raise ErrorReglaNegocio("Conserva las combinaciones del juego.", regla="RN-18")
        if juego.tipo_juego != "cartas" and any(p != int(p) for p in datos.pagos.values()):
            raise ErrorReglaNegocio(
                "Los multiplicadores de este juego deben ser enteros.", regla="RN-18"
            )
        previo = {
            "id_juego": str(id_juego),
            "version": anterior.version_config,
            "habilitado": juego.habilitado,
            "apuesta_minima": anterior.apuesta_minima,
            "apuesta_maxima": anterior.apuesta_maxima,
            "pagos": {regla.combinacion: str(regla.multiplicador) for regla in reglas},
        }
        nueva_version = anterior.version_config + 1
        juego.habilitado = datos.habilitado
        anterior.vigente = False
        await db.flush()
        nueva = ConfiguracionJuego(
            id_configuracion=uuid4(),
            id_juego=id_juego,
            version_config=nueva_version,
            apuesta_minima=datos.apuesta_minima,
            apuesta_maxima=datos.apuesta_maxima,
            fecha_vigencia=datetime.now(UTC),
            vigente=True,
        )
        db.add(nueva)
        await db.flush()
        db.add_all(
            [
                ReglaPago(
                    id_regla_pago=uuid4(),
                    id_configuracion=nueva.id_configuracion,
                    combinacion=regla.combinacion,
                    multiplicador=datos.pagos[regla.combinacion],
                    descripcion_regla=regla.descripcion_regla,
                )
                for regla in reglas
            ]
        )
        await db.flush()
        await juegos_http.registrar_evento(
            "cambio_configuracion",
            UUID(admin.id_usuario),
            _ip_origen(solicitud),
            {**datos.model_dump(mode="json"), "id_juego": str(id_juego), "version": nueva_version},
            previo,
        )
    return {"version": nueva_version}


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
