"""Saga de apuesta. Cada fase queda confirmada antes del siguiente movimiento remoto."""

import asyncio
import json
import logging
from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import or_, select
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
    apuestas: list[juegos_http.LineaApuesta] | None = None,
) -> Partida:
    lineas = apuestas or [juegos_http.LineaApuesta(tipo="linea", seleccion="tirada", monto=monto)]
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
            juego = await db.get(Juego, config.id_juego)
            if juego is None:
                raise ErrorNoEncontrado("El juego no está habilitado.")
            if (juego.tipo_juego == "mesa") != bool(apuestas):
                raise ErrorReglaNegocio(
                    "La selección de apuestas no corresponde al juego.", regla="RN-14"
                )
            if juego.tipo_juego == "cartas" and await db.scalar(
                select(Partida.id_partida)
                .join(ConfiguracionJuego)
                .where(
                    Partida.id_sesion == id_sesion,
                    Partida.estado_partida == "en_curso",
                    ConfiguracionJuego.id_juego == juego.id_juego,
                )
                .limit(1)
            ):
                raise ErrorConflicto(
                    "Ya tienes una mano de blackjack en curso.", codigo="MANO_EN_CURSO"
                )
            if apuestas:
                await juegos_http.validar_apuestas(
                    juego.ruta_servicio,
                    monto,
                    config.apuesta_minima,
                    config.apuesta_maxima,
                    config.version_config,
                    await _pagos(db, config.id_configuracion),
                    apuestas,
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
            db.add_all(
                [
                    Apuesta(
                        id_apuesta=uuid4(),
                        id_partida=id_partida,
                        tipo_apuesta=linea.tipo,
                        seleccion=linea.seleccion,
                        monto_apuesta=linea.monto,
                    )
                    for linea in lineas
                ]
            )
        else:
            previa = await db.get(ConfiguracionJuego, existente.id_configuracion)
            if (
                existente.id_sesion != id_sesion
                or existente.monto_apostado != monto
                or (previa is None or previa.id_juego != id_juego)
            ):
                raise ErrorConflicto("La solicitud difiere de la partida original.")
            guardadas = await consultar_apuestas(db, id_partida)
            if sorted((a.tipo, a.seleccion, a.monto) for a in lineas) != sorted(
                (a.tipo_apuesta, a.seleccion, a.monto_apuesta) for a in guardadas
            ):
                raise ErrorConflicto("La selección difiere de la partida original.")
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
            if partida.fase_saga == "esperar_accion":
                sesion = await db.get(SesionJuego, partida.id_sesion)
                if sesion is not None and _vigente(sesion):
                    break
                partida.fase_saga = "compensacion"
            await _avanzar(db, partida, usuario)
            if partida.estado_partida != "en_curso" or partida.fase_saga == "esperar_accion":
                break
    if partida.rechazo:
        raise ErrorReglaNegocio(
            partida.rechazo.get("mensaje") or "Apuesta rechazada.",
            codigo=partida.rechazo.get("codigo"),
            regla=partida.rechazo.get("regla"),
        )
    return partida


def _vigente(sesion: SesionJuego) -> bool:
    return sesion.estado_sesion == "abierta" and datetime.now(UTC) < sesion.fecha_inicio + DURACION


async def consultar_partida(db: AsyncSession, usuario: UUID, id_partida: UUID) -> Partida:
    async with db.begin():
        existe = await db.scalar(
            select(Partida.id_partida)
            .join(SesionJuego)
            .where(
                Partida.id_partida == id_partida,
                SesionJuego.id_usuario == usuario,
            )
        )
    if existe is None:
        raise ErrorNoEncontrado("La partida no existe.")
    return await procesar(db, id_partida, usuario)


async def mano_activa(db: AsyncSession, usuario: UUID, id_sesion: UUID) -> Partida | None:
    async with db.begin():
        await _buscar_sesion(db, usuario, id_sesion)
        id_partida = await db.scalar(
            select(Partida.id_partida)
            .join(ConfiguracionJuego)
            .join(Juego)
            .where(
                Partida.id_sesion == id_sesion,
                Partida.estado_partida == "en_curso",
                Juego.tipo_juego == "cartas",
            )
            .limit(1)
        )
    return await procesar(db, id_partida, usuario) if id_partida is not None else None


async def actuar_blackjack(
    db: AsyncSession,
    usuario: UUID,
    id_partida: UUID,
    accion: Literal["pedir", "plantarse", "abandonar"],
    revision: int,
) -> Partida:
    async with db.begin():
        fila = (
            await db.execute(
                select(Partida, SesionJuego)
                .join(SesionJuego)
                .where(
                    Partida.id_partida == id_partida,
                    SesionJuego.id_usuario == usuario,
                )
                .with_for_update(of=Partida)
            )
        ).one_or_none()
        if fila is None:
            raise ErrorNoEncontrado("La partida no existe.")
        partida, sesion = fila
        repetida = revision + 1 == partida.revision_mano and accion == partida.ultima_accion
        if not repetida:
            if partida.fase_saga != "esperar_accion" or partida.revision_mano != revision:
                raise ErrorConflicto("La mano cambió. Consulta su estado antes de volver a jugar.")
            if accion == "abandonar" or not _vigente(sesion):
                partida.fase_saga = "compensacion"
            else:
                config, juego = await _configuracion(db, partida)
                resultado = await _blackjack(db, partida, config, juego, accion=accion)
                _aplicar_mano(partida, resultado)
            partida.revision_mano += 1
            partida.ultima_accion = accion
    return await procesar(db, id_partida, usuario)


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
                if isinstance(resultado, juegos_http.ResultadoBlackjack):
                    _aplicar_mano(partida, resultado)
                    return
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
            apuestas = await consultar_apuestas(db, pid)
            if len(apuestas) == 1:
                apuestas[0].monto_pago = partida.monto_premio
            _terminar(partida, "cerrada")
        case "compensacion":
            saldo = await juegos_http.movimiento(usuario, pid, "devolucion", monto, ip)
            await juegos_http.auditar("partida_anulada", usuario, pid, ip, {"devuelto": monto})
            partida.saldo_final = saldo.model_dump()
            for apuesta in await consultar_apuestas(db, pid):
                apuesta.monto_pago = 0
            partida.resultado = None
            partida.mano_privada = None
            partida.mano_publica = None
            partida.monto_premio = 0
            _terminar(partida, "anulada")
        case _:
            raise ErrorConflicto("La fase de la partida es inválida.")


def _terminar(partida: Partida, estado: str) -> None:
    partida.estado_partida = estado
    partida.fase_saga = "terminada"
    partida.fecha_cierre = datetime.now(UTC)


async def _configuracion(db: AsyncSession, partida: Partida) -> tuple[ConfiguracionJuego, Juego]:
    config, juego = (
        await db.execute(
            select(ConfiguracionJuego, Juego)
            .join(Juego)
            .where(
                ConfiguracionJuego.id_configuracion == partida.id_configuracion,
            )
        )
    ).one()
    return config, juego


async def _blackjack(
    db: AsyncSession,
    partida: Partida,
    config: ConfiguracionJuego,
    juego: Juego,
    *,
    accion: Literal["pedir", "plantarse"] | None = None,
) -> juegos_http.ResultadoBlackjack:
    tabla = await db.scalars(
        select(ReglaPago).where(ReglaPago.id_configuracion == config.id_configuracion)
    )
    pagos = {regla.combinacion: str(regla.multiplicador) for regla in tabla}
    return await juegos_http.blackjack(
        juego.ruta_servicio,
        partida.monto_apostado,
        config.apuesta_minima,
        config.apuesta_maxima,
        config.version_config,
        pagos,
        accion=accion,
        estado=partida.mano_privada,
    )


def _aplicar_mano(partida: Partida, resultado: juegos_http.ResultadoBlackjack) -> None:
    partida.mano_publica = resultado.vista.model_dump()
    if resultado.vista.desenlace == "en_curso":
        partida.mano_privada = resultado.estado
        partida.fase_saga = "esperar_accion"
    else:
        partida.mano_privada = None
        partida.resultado = json.dumps([resultado.vista.desenlace])
        partida.monto_premio = resultado.premio
        partida.fase_saga = "auditar_resultado"


async def _resolver(
    db: AsyncSession, partida: Partida
) -> juegos_http.ResultadoJuego | juegos_http.ResultadoBlackjack:
    config, juego = await _configuracion(db, partida)
    if juego.tipo_juego == "cartas":
        return await _blackjack(db, partida, config, juego)
    pagos = await _pagos(db, config.id_configuracion)
    if juego.tipo_juego == "mesa":
        filas = await consultar_apuestas(db, partida.id_partida)
        resultado = await juegos_http.resolver(
            juego.ruta_servicio,
            partida.monto_apostado,
            config.apuesta_minima,
            config.apuesta_maxima,
            config.version_config,
            pagos,
            apuestas=[
                juegos_http.LineaApuesta(
                    tipo=a.tipo_apuesta, seleccion=a.seleccion, monto=a.monto_apuesta
                )
                for a in filas
            ],
        )
        creditos = resultado.pagos_apuestas
        if (
            creditos is None
            or len(creditos) != len(filas)
            or min(creditos, default=0) < 0
            or sum(creditos) != resultado.premio
        ):
            raise ErrorServicioExterno("Liquidación de ruleta inválida.")
        for apuesta, credito in zip(filas, creditos, strict=True):
            apuesta.monto_pago = credito
        return resultado
    return await juegos_http.resolver(
        juego.ruta_servicio,
        partida.monto_apostado,
        config.apuesta_minima,
        config.apuesta_maxima,
        config.version_config,
        pagos,
    )


async def _pagos(db: AsyncSession, id_configuracion: UUID) -> dict[str, int]:
    tabla = await db.scalars(
        select(ReglaPago).where(ReglaPago.id_configuracion == id_configuracion)
    )
    return {regla.combinacion: int(regla.multiplicador) for regla in tabla}


async def consultar_apuestas(db: AsyncSession, id_partida: UUID) -> list[Apuesta]:
    return list(
        await db.scalars(
            select(Apuesta)
            .where(Apuesta.id_partida == id_partida)
            .order_by(
                Apuesta.tipo_apuesta,
                Apuesta.seleccion,
                Apuesta.monto_apuesta,
                Apuesta.id_apuesta,
            )
        )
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
                            or_(
                                Partida.fase_saga != "esperar_accion",
                                SesionJuego.estado_sesion != "abierta",
                                SesionJuego.fecha_inicio <= ahora - DURACION,
                            ),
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
