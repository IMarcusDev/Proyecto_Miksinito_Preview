"""Entorno de Alembic asíncrono.

Las migraciones se ejecutan con el usuario **migrador** (dueño del esquema); el servicio
atiende solicitudes con el usuario de aplicación, que solo tiene privilegios DML mínimos.
Cada servicio usa su propia tabla de versiones para poder compartir una base (bd_auditoria).
"""

import asyncio

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.modelos import Base

TABLA_VERSIONES = "alembic_version___SERVICIO__"

metadatos_objetivo = Base.metadata


def _url() -> str:
    configuracion = obtener_configuracion()
    return configuracion.url_bd_migracion or configuracion.url_bd


def ejecutar_sin_conexion() -> None:
    context.configure(
        url=_url(),
        target_metadata=metadatos_objetivo,
        literal_binds=True,
        version_table=TABLA_VERSIONES,
    )
    with context.begin_transaction():
        context.run_migrations()


def _migrar(conexion: Connection) -> None:
    context.configure(
        connection=conexion,
        target_metadata=metadatos_objetivo,
        version_table=TABLA_VERSIONES,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def ejecutar_con_conexion() -> None:
    motor = create_async_engine(_url())
    async with motor.connect() as conexion:
        await conexion.run_sync(_migrar)
    await motor.dispose()


if context.is_offline_mode():
    ejecutar_sin_conexion()
else:
    asyncio.run(ejecutar_con_conexion())
