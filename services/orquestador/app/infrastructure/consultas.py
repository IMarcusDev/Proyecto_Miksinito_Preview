"""Lecturas del catálogo y del historial en bd_juegos."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.modelos import ConfiguracionJuego, Juego, Partida, SesionJuego


async def catalogo(db: AsyncSession, ahora: datetime) -> list[tuple[Juego, ConfiguracionJuego]]:
    consulta = (
        select(Juego, ConfiguracionJuego)
        .join(ConfiguracionJuego, ConfiguracionJuego.id_juego == Juego.id_juego)
        .where(ConfiguracionJuego.vigente, ConfiguracionJuego.fecha_vigencia <= ahora)
        .order_by(Juego.nombre_juego, Juego.id_juego)
    )
    return [(juego, config) for juego, config in (await db.execute(consulta)).tuples()]


async def historial(
    db: AsyncSession, id_usuario: UUID, pagina: int, tamano: int
) -> list[tuple[Partida, str]]:
    consulta = (
        select(Partida, Juego.nombre_juego)
        .join(SesionJuego, SesionJuego.id_sesion == Partida.id_sesion)
        .join(ConfiguracionJuego, ConfiguracionJuego.id_configuracion == Partida.id_configuracion)
        .join(Juego, Juego.id_juego == ConfiguracionJuego.id_juego)
        .where(SesionJuego.id_usuario == id_usuario)
        .order_by(Partida.fecha_inicio.desc(), Partida.id_partida.desc())
        .offset((pagina - 1) * tamano)
        .limit(tamano)
    )
    return [(partida, juego) for partida, juego in (await db.execute(consulta)).tuples()]
