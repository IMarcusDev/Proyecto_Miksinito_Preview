"""CP-R05 contra PostgreSQL real: cadena bajo concurrencia y bitácora inalterable.

Requiere el stack de pruebas y ``PRUEBAS_INTEGRACION=1``. ``URL_BD`` es el usuario de
aplicación; ``URL_BD_MIGRACION`` (opcional) el migrador, dueño de la tabla.
"""

import asyncio
import os
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import create_async_engine

from app.application.bitacora import NuevoEvento, RegistrarEvento, VerificarCadena
from app.infrastructure.bd import cerrar_motor, obtener_fabrica_sesiones
from app.infrastructure.repositorio import RepositorioBitacoraSql

pytestmark = [
    pytest.mark.integracion,
    pytest.mark.skipif(
        os.getenv("PRUEBAS_INTEGRACION") != "1", reason="requiere PRUEBAS_INTEGRACION=1"
    ),
]


@pytest.fixture
async def repositorio() -> RepositorioBitacoraSql:
    yield RepositorioBitacoraSql(obtener_fabrica_sesiones())  # type: ignore[misc]
    await cerrar_motor()


async def test_rn20_veinte_eventos_concurrentes_forman_una_cadena_integra(
    repositorio: RepositorioBitacoraSql,
) -> None:
    registrar = RegistrarEvento(repositorio)
    jugador = uuid.uuid4()

    await asyncio.gather(
        *(
            registrar.ejecutar(NuevoEvento("acceso_fallido", f"Intento {i}", "10.1.1.1", jugador))
            for i in range(20)
        )
    )

    resultado = await VerificarCadena(repositorio).ejecutar()
    assert resultado.integra, resultado
    assert resultado.total_eventos >= 20


@pytest.mark.parametrize(
    "sentencia",
    [
        "UPDATE evento_auditoria SET descripcion_evento = 'alterado'",
        "DELETE FROM evento_auditoria",
        "TRUNCATE evento_auditoria",
    ],
)
async def test_cpr05_el_usuario_de_aplicacion_no_modifica_la_bitacora(
    repositorio: RepositorioBitacoraSql, sentencia: str
) -> None:
    await RegistrarEvento(repositorio).ejecutar(NuevoEvento("acceso_exitoso", "x", "10.1.1.1"))

    async with obtener_fabrica_sesiones()() as sesion:
        with pytest.raises(DBAPIError, match=r"permission denied|solo inserción"):
            await sesion.execute(text(sentencia))


@pytest.mark.skipif(not os.getenv("URL_BD_MIGRACION"), reason="requiere URL_BD_MIGRACION")
@pytest.mark.parametrize(
    "sentencia",
    [
        "UPDATE evento_auditoria SET descripcion_evento = 'alterado'",
        "DELETE FROM evento_auditoria",
    ],
)
async def test_cpr05_ni_el_dueno_de_la_tabla_la_modifica(sentencia: str) -> None:
    motor = create_async_engine(os.environ["URL_BD_MIGRACION"])
    try:
        async with motor.connect() as conexion:
            with pytest.raises(DBAPIError, match="solo inserción"):
                await conexion.execute(text(sentencia))
    finally:
        await motor.dispose()


async def test_el_catalogo_de_tipos_no_se_modifica_desde_la_aplicacion(
    repositorio: RepositorioBitacoraSql,
) -> None:
    async with obtener_fabrica_sesiones()() as sesion:
        with pytest.raises(DBAPIError, match="permission denied"):
            await sesion.execute(
                text("DELETE FROM tipo_evento WHERE nombre_evento = 'compra_fichas'")
            )
