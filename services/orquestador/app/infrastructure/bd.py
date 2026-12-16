"""Acceso a PostgreSQL con SQLAlchemy asíncrono.

Patrón Singleton aplicado al **pool**, no a una conexión: el motor (``AsyncEngine``) y la
fábrica de sesiones se crean una sola vez por proceso; cada solicitud obtiene su propia
sesión del pool y la cierra al terminar. Compartir una conexión entre solicitudes rompería
las transacciones concurrentes (RN-16, RNF-03). Ver ADR-005.
"""

from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.infrastructure.configuracion import obtener_configuracion


@lru_cache
def obtener_motor() -> AsyncEngine:
    """Motor único con su pool de conexiones."""
    configuracion = obtener_configuracion()
    return create_async_engine(
        configuracion.url_bd,
        pool_size=configuracion.tamano_pool,
        max_overflow=configuracion.max_desborde_pool,
        pool_pre_ping=True,
    )


@lru_cache
def obtener_fabrica_sesiones() -> async_sessionmaker[AsyncSession]:
    """Fábrica única de sesiones ligada al motor singleton."""
    return async_sessionmaker(obtener_motor(), expire_on_commit=False)


async def obtener_sesion() -> AsyncIterator[AsyncSession]:
    """Dependencia por solicitud: abre una sesión del pool y la cierra al terminar."""
    async with obtener_fabrica_sesiones()() as sesion:
        yield sesion


async def obtener_sesion_apuesta() -> AsyncIterator[AsyncSession]:
    """Reutiliza la conexión de la apuesta entre las transacciones de la saga."""
    async with (
        obtener_motor().connect() as conexion,
        obtener_fabrica_sesiones()(bind=conexion) as sesion,
    ):
        yield sesion


async def cerrar_motor() -> None:
    """Libera el pool al apagar el servicio."""
    if obtener_motor.cache_info().currsize:
        await obtener_motor().dispose()
        obtener_fabrica_sesiones.cache_clear()
        obtener_motor.cache_clear()


class ComprobadorBaseDatos:
    """Adaptador del puerto ``ComprobadorDependencia`` para la base de datos propia."""

    nombre = "bd"

    def __init__(self, motor: AsyncEngine) -> None:
        self._motor = motor

    async def comprobar(self) -> bool:
        async with self._motor.connect() as conexion:
            await conexion.execute(text("SELECT 1"))
        return True
