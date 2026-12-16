"""Saga de apuesta. Cada fase queda confirmada antes del siguiente movimiento remoto."""

import asyncio
import json
import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.errores import (
    ErrorConflicto,
    ErrorNoEncontrado,
    ErrorReglaNegocio,
    ErrorServicioExterno,
)
from app.infrastructure import juegos_http
from app.infrastructure.bd import obtener_fabrica_sesiones
from app.infrastructure.modelos import (
    Apuesta,
    ConfiguracionJuego,
    Juego,
    Partida,
    ReglaPago,
    SesionJuego,
)

DURACION = timedelta(minutes=120)
_registro = logging.getLogger(__name__)


def _cerrar_sesion(sesion: SesionJuego, ahora: datetime, estado: str) -> None:
    sesion.fecha_fin = min(ahora, sesion.fecha_inicio + DURACION)
    sesion.minutos_jugados = int((sesion.fecha_fin - sesion.fecha_inicio) // timedelta(minutes=1))
    sesion.estado_sesion = estado


async def iniciar_sesion(db: AsyncSession, usuario: UUID) -> SesionJuego:
    async with db.begin():
        ahora = datetime.now(UTC)
        consulta = select(SesionJuego).where(
            SesionJuego.id_usuario == usuario,
            SesionJuego.estado_sesion == "abierta",
        )
        actual = await db.scalar(consulta.with_for_update())
        if actual and ahora < actual.fecha_inicio + DURACION:
            return actual
        if actual:
            _cerrar_sesion(actual, ahora, "cerrada_limite")
            await db.flush()
        await db.execute(
            insert(SesionJuego)
            .values(
                id_sesion=uuid4(),
                id_usuario=usuario,
                fecha_inicio=ahora,
                minutos_jugados=0,
                estado_sesion="abierta",
            )
            .on_conflict_do_nothing()
        )
        return (await db.scalars(consulta)).one()


async def _buscar_sesion(db: AsyncSession, usuario: UUID, id_sesion: UUID) -> SesionJuego:
    sesion = await db.scalar(
        select(SesionJuego)
        .where(
            SesionJuego.id_sesion == id_sesion,
            SesionJuego.id_usuario == usuario,
        )
        .with_for_update()
    )
    if sesion is None:
        raise ErrorNoEncontrado("La sesión de juego no existe.")
    return sesion


async def cerrar_sesion(db: AsyncSession, usuario: UUID, id_sesion: UUID) -> None:
    async with db.begin():
        sesion = await _buscar_sesion(db, usuario, id_sesion)
        if sesion.estado_sesion == "abierta":
            ahora = datetime.now(UTC)
            estado = (
                "cerrada_limite" if ahora >= sesion.fecha_inicio + DURACION else "cerrada_jugador"
            )
            _cerrar_sesion(sesion, ahora, estado)


async def _juego_vigente(db: AsyncSession, id_juego: UUID, ahora: datetime) -> ConfiguracionJuego:
    config = await db.scalar(
        select(ConfiguracionJuego)
        .join(Juego)
        .where(
            Juego.id_juego == id_juego,
            Juego.habilitado,
            ConfiguracionJuego.vigente,
            ConfiguracionJuego.fecha_vigencia <= ahora,
        )
    )
    if config is None:
        raise ErrorNoEncontrado("El juego no está habilitado.", codigo="JUEGO_NO_DISPONIBLE")
    return config


async def registrar_apuesta(
    db: AsyncSession,
    usuario: UUID,
    id_sesion: UUID,
    id_juego: UUID,
    id_partida: UUID,
    monto: int,
    ip: str,
) -> Partida:
    async with db.begin():
        sesion = await _buscar_sesion(db, usuario, id_sesion)
        existente = await db.get(Partida, id_partida)
        if existente is None:
            ahora = datetime.now(UTC)
            if sesion.estado_sesion != "abierta" or ahora >= sesion.fecha_inicio + DURACION:
                raise ErrorReglaNegocio(
                    "La sesión de juego está cerrada.", codigo="SESION_CERRADA", regla="RN-11"
                )
            config = await _juego_vigente(db, id_juego, ahora)
            if not config.apuesta_minima <= monto <= config.apuesta_maxima:
                raise ErrorReglaNegocio(
                    f"Apuesta entre {config.apuesta_minima} y {config.apuesta_maxima} fichas.",
                    codigo="APUESTA_FUERA_DE_RANGO",
                    regla="RN-14",
                )
            creada = await db.scalar(
                insert(Partida)
                .values(
                    id_partida=id_partida,
                    id_sesion=id_sesion,
                    id_configuracion=config.id_configuracion,
                    estado_partida="en_curso",
                    monto_apostado=monto,
                    fecha_inicio=ahora,
                    ip_origen=ip,
                )
                .on_conflict_do_nothing()
                .returning(Partida.id_partida)
            )
            if creada is None:
                raise ErrorConflicto("El identificador de partida ya está en uso.")
            db.add(
                Apuesta(
                    id_apuesta=uuid4(),
                    id_partida=id_partida,
                    tipo_apuesta="linea",
                    seleccion="tirada",
                    monto_apuesta=monto,
                )
            )
        else:
            previa = await db.get(ConfiguracionJuego, existente.id_configuracion)
            if (
                existente.id_sesion != id_sesion
                or existente.monto_apostado != monto
                or (previa is None or previa.id_juego != id_juego)
            ):
                raise ErrorConflicto("La solicitud difiere de la partida original.")
    return await procesar(db, id_partida, usuario)


async def procesar(db: AsyncSession, id_partida: UUID, usuario: UUID) -> Partida:
    while True:
        async with db.begin():
            partida = (
                await db.scalars(
                    select(Partida)
                    .where(
                        Partida.id_partida == id_partida,
                    )
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).one()
            if partida.estado_partida != "en_curso":
                break
            await _avanzar(db, partida, usuario)
            if partida.estado_partida != "en_curso":
                break
    if partida.rechazo:
        raise ErrorReglaNegocio(
            partida.rechazo.get("mensaje") or "Apuesta rechazada.",
            codigo=partida.rechazo.get("codigo"),
            regla=partida.rechazo.get("regla"),
        )
    return partida


async def _avanzar(db: AsyncSession, partida: Partida, usuario: UUID) -> None:
    pid, monto, ip = partida.id_partida, partida.monto_apostado, partida.ip_origen
    match partida.fase_saga:
        case "debito":
            try:
                saldo = await juegos_http.movimiento(usuario, pid, "apuesta", monto, ip)
            except ErrorReglaNegocio as error:
                partida.rechazo = {
                    "mensaje": error.mensaje,
                    "codigo": error.codigo,
                    "regla": error.regla,
                }
                _terminar(partida, "anulada")
            else:
                partida.saldo_final = saldo.model_dump()
                partida.fase_saga = "sorteo"
        case "sorteo":
            try:
                await juegos_http.auditar("apuesta", usuario, pid, ip, {"monto": monto})
                resultado = await _resolver(db, partida)
                serializado = json.dumps(resultado.resultado, ensure_ascii=False)
                if len(serializado) > 200:
                    raise ErrorServicioExterno("El resultado supera el tamaño admitido.")
            except ErrorServicioExterno:
                partida.fase_saga = "compensacion"
            else:
                partida.resultado = serializado
                partida.monto_premio = resultado.premio
                partida.fase_saga = "auditar_resultado"
        case "auditar_resultado":
            try:
                await juegos_http.auditar(
                    "resultado_partida",
                    usuario,
                    pid,
                    ip,
                    {
                        "resultado": json.loads(partida.resultado or "[]"),
                        "premio": partida.monto_premio,
                    },
                )
            except ErrorServicioExterno:
                partida.fase_saga = "compensacion"
            else:
                partida.fase_saga = "liquidacion"
        case "liquidacion":
            if partida.monto_premio:
                try:
                    saldo = await juegos_http.movimiento(
                        usuario, pid, "premio", partida.monto_premio, ip
                    )
                except juegos_http.PremioNoAplicado:
                    partida.fase_saga = "compensacion"
                    return
                partida.saldo_final = saldo.model_dump()
            apuesta = (await db.scalars(select(Apuesta).where(Apuesta.id_partida == pid))).one()
            apuesta.monto_pago = partida.monto_premio
            _terminar(partida, "cerrada")
        case "compensacion":
            saldo = await juegos_http.movimiento(usuario, pid, "devolucion", monto, ip)
            await juegos_http.auditar("partida_anulada", usuario, pid, ip, {"devuelto": monto})
            partida.saldo_final = saldo.model_dump()
            partida.resultado = None
            partida.monto_premio = 0
            _terminar(partida, "anulada")
        case _:
            raise ErrorConflicto("La fase de la partida es inválida.")


def _terminar(partida: Partida, estado: str) -> None:
    partida.estado_partida = estado
    partida.fase_saga = "terminada"
    partida.fecha_cierre = datetime.now(UTC)


async def _resolver(db: AsyncSession, partida: Partida) -> juegos_http.ResultadoJuego:
    config, juego = (
        await db.execute(
            select(ConfiguracionJuego, Juego)
            .join(Juego)
            .where(
                ConfiguracionJuego.id_configuracion == partida.id_configuracion,
            )
        )
    ).one()
    tabla = await db.scalars(
        select(ReglaPago).where(ReglaPago.id_configuracion == config.id_configuracion)
    )
    pagos = {regla.combinacion: int(regla.multiplicador) for regla in tabla}
    return await juegos_http.resolver(
        juego.ruta_servicio,
        partida.monto_apostado,
        config.apuesta_minima,
        config.apuesta_maxima,
        config.version_config,
        pagos,
    )


async def reconciliar_periodicamente() -> None:
    fabrica = obtener_fabrica_sesiones()
    while True:
        await asyncio.sleep(5)
        try:
            async with fabrica.begin() as db:
                ahora = datetime.now(UTC)
                vencidas = await db.scalars(
                    select(SesionJuego)
                    .where(
                        SesionJuego.estado_sesion == "abierta",
                        SesionJuego.fecha_inicio <= ahora - DURACION,
                    )
                    .with_for_update(skip_locked=True)
                )
                for sesion in vencidas:
                    _cerrar_sesion(sesion, ahora, "cerrada_limite")
                pendientes = (
                    await db.execute(
                        select(Partida.id_partida, SesionJuego.id_usuario)
                        .join(SesionJuego)
                        .where(
                            Partida.estado_partida == "en_curso",
                            Partida.fecha_inicio <= ahora - timedelta(seconds=15),
                        )
                        .order_by(Partida.fecha_inicio)
                        .limit(50)
                    )
                ).all()
            for partida, usuario in pendientes:
                try:
                    async with fabrica() as db:
                        await procesar(db, partida, usuario)
                except ErrorReglaNegocio:
                    continue
                except ErrorServicioExterno:
                    _registro.warning("La partida %s sigue pendiente de reconciliación", partida)
        except Exception:
            _registro.exception("No se pudo reconciliar el estado del juego")
