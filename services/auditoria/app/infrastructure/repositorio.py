"""Repositorio SQL de la bitácora (adaptador de ``RepositorioBitacora``)."""

from collections.abc import AsyncIterator, Callable
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.application.bitacora import FiltroEventos, PaginaEventos
from app.domain.bitacora import HASH_GENESIS, EventoAuditoria
from app.domain.errores import ErrorValidacion
from app.infrastructure.modelos import EventoAuditoriaModelo as Evento
from app.infrastructure.modelos import TipoEventoModelo as Tipo

# Clave del candado consultivo que serializa la inserción de eventos encadenados.
CLAVE_CANDADO_CADENA = 20_261_120


def _a_dominio(fila: Any) -> EventoAuditoria:
    evento: Evento = fila[0]
    return EventoAuditoria(
        id_evento=evento.id_evento,
        tipo_evento=fila[1],
        id_usuario=evento.id_usuario,
        fecha_evento=evento.fecha_evento,
        descripcion_evento=evento.descripcion_evento,
        datos_anteriores=evento.datos_anteriores,
        datos_nuevos=evento.datos_nuevos,
        ip_origen=evento.ip_origen,
        hash_anterior=evento.hash_anterior,
        hash_evento=evento.hash_evento,
    )


def _con_tipo() -> Select[Evento, str]:
    return select(Evento, Tipo.nombre_evento).join(
        Tipo, Evento.id_tipo_evento == Tipo.id_tipo_evento
    )


class RepositorioBitacoraSql:
    def __init__(self, fabrica: async_sessionmaker[AsyncSession]) -> None:
        self._fabrica = fabrica

    async def existe(self, id_evento: UUID) -> bool:
        async with self._fabrica() as sesion:
            return await sesion.get(Evento, id_evento) is not None

    async def guardar_reporte(self, id_evento: UUID, formato: str, cantidad: int) -> None:
        async with self._fabrica.begin() as sesion:
            await sesion.execute(
                text("""
                INSERT INTO reporte_exportado (id_evento, formato, cantidad_eventos)
                VALUES (:id, :formato, :cantidad)
            """),
                {"id": id_evento, "formato": formato, "cantidad": cantidad},
            )

    async def agregar(self, construir: Callable[[str], EventoAuditoria]) -> EventoAuditoria:
        async with self._fabrica() as sesion, sesion.begin():
            await sesion.execute(
                text("SELECT pg_advisory_xact_lock(:clave)"), {"clave": CLAVE_CANDADO_CADENA}
            )
            ultimo = await sesion.scalar(
                select(Evento.hash_evento).order_by(Evento.secuencia.desc()).limit(1)
            )
            evento = construir(ultimo or HASH_GENESIS)
            id_tipo = await sesion.scalar(
                select(Tipo.id_tipo_evento).where(Tipo.nombre_evento == evento.tipo_evento)
            )
            if id_tipo is None:
                raise ErrorValidacion(
                    f"El tipo de evento '{evento.tipo_evento}' no está sembrado en la base.",
                    codigo="TIPO_EVENTO_DESCONOCIDO",
                )
            sesion.add(
                Evento(
                    id_evento=evento.id_evento,
                    id_tipo_evento=id_tipo,
                    id_usuario=evento.id_usuario,
                    fecha_evento=evento.fecha_evento,
                    descripcion_evento=evento.descripcion_evento,
                    datos_anteriores=evento.datos_anteriores,
                    datos_nuevos=evento.datos_nuevos,
                    ip_origen=evento.ip_origen,
                    hash_anterior=evento.hash_anterior,
                    hash_evento=evento.hash_evento,
                )
            )
        return evento

    async def consultar(
        self, filtro: FiltroEventos, desplazamiento: int, limite: int | None
    ) -> PaginaEventos:
        consulta = _con_tipo()
        if filtro.id_usuario:
            consulta = consulta.where(Evento.id_usuario == filtro.id_usuario)
        if filtro.tipo_evento:
            consulta = consulta.where(Tipo.nombre_evento == filtro.tipo_evento)
        if filtro.desde:
            consulta = consulta.where(Evento.fecha_evento >= filtro.desde)
        if filtro.hasta:
            consulta = consulta.where(Evento.fecha_evento <= filtro.hasta)
        async with self._fabrica() as sesion:
            if limite is None:
                filas = await sesion.execute(consulta.order_by(Evento.secuencia.desc()))
                eventos = [_a_dominio(fila) for fila in filas]
                return PaginaEventos(len(eventos), eventos)
            total = await sesion.scalar(select(func.count()).select_from(consulta.subquery()))
            filas = await sesion.execute(
                consulta.order_by(Evento.secuencia.desc()).offset(desplazamiento).limit(limite)
            )
            return PaginaEventos(total or 0, [_a_dominio(fila) for fila in filas])

    async def recorrer_en_orden(self) -> AsyncIterator[EventoAuditoria]:
        async with self._fabrica() as sesion:
            resultado = await sesion.stream(
                _con_tipo().order_by(Evento.secuencia).execution_options(yield_per=500)
            )
            async for fila in resultado:
                yield _a_dominio(fila)
