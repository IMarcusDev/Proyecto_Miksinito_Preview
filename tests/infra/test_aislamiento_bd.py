"""Cada servicio solo puede conectarse a su propia base y con privilegios mínimos (ADR-003).

Requiere ``docker compose -f docker-compose.test.yml up`` y ``PRUEBAS_INTEGRACION=1``.
"""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import asyncpg
import pytest

from tests.entorno import BASES, CREDENCIALES, BaseDeDatos, Credencial, requiere_stack

pytestmark = [pytest.mark.integracion, requiere_stack]

ERRORES_DE_ACCESO = (
    asyncpg.InvalidPasswordError,
    asyncpg.InvalidAuthorizationSpecificationError,
    asyncpg.InsufficientPrivilegeError,
    asyncpg.InvalidCatalogNameError,
)


@asynccontextmanager
async def conectar(credencial: Credencial, base: BaseDeDatos) -> AsyncIterator[asyncpg.Connection]:
    conexion = await asyncpg.connect(
        host="localhost",
        port=base.puerto,
        user=credencial.rol,
        password=credencial.clave,
        database=base.nombre,
        timeout=5,
    )
    try:
        yield conexion
    finally:
        await conexion.close()


def _credencial(rol: str) -> Credencial:
    return next(c for c in CREDENCIALES if c.rol == rol)


def _base(nombre: str) -> BaseDeDatos:
    return next(b for b in BASES if b.nombre == nombre)


@pytest.mark.parametrize("credencial", CREDENCIALES, ids=lambda c: c.rol)
async def test_cada_credencial_se_conecta_a_su_propia_base(credencial: Credencial) -> None:
    async with conectar(credencial, _base(credencial.base_propia)) as conexion:
        assert await conexion.fetchval("SELECT current_user") == credencial.rol


@pytest.mark.parametrize(
    ("credencial", "base"),
    [(c, b) for c in CREDENCIALES for b in BASES if b.nombre != c.base_propia],
    ids=lambda valor: getattr(valor, "rol", None) or getattr(valor, "nombre", ""),
)
async def test_ninguna_credencial_accede_a_otra_base(
    credencial: Credencial, base: BaseDeDatos
) -> None:
    with pytest.raises(ERRORES_DE_ACCESO):
        async with conectar(credencial, base):
            pass


@pytest.mark.parametrize("rol", ["app_usuarios", "app_orquestador", "app_auditoria"])
async def test_el_usuario_de_aplicacion_no_ejecuta_ddl(rol: str) -> None:
    credencial = _credencial(rol)
    async with conectar(credencial, _base(credencial.base_propia)) as conexion:
        with pytest.raises(asyncpg.InsufficientPrivilegeError):
            await conexion.execute("CREATE TABLE intruso (id int)")


@asynccontextmanager
async def tabla_temporal(rol_migrador: str) -> AsyncIterator[str]:
    """Crea una tabla como el migrador (dueño) para comprobar los privilegios por defecto."""
    credencial = _credencial(rol_migrador)
    tabla = f"prueba_privilegios_{uuid.uuid4().hex[:8]}"
    async with conectar(credencial, _base(credencial.base_propia)) as conexion:
        await conexion.execute(f"CREATE TABLE {tabla} (id int PRIMARY KEY, dato text)")
        try:
            yield tabla
        finally:
            await conexion.execute(f"DROP TABLE {tabla}")


async def test_auditoria_solo_inserta_y_lee_nunca_modifica_ni_borra() -> None:
    """RN-20 / RNF-05 a nivel de privilegios (el trigger anti UPDATE/DELETE llega en la I1)."""
    app_auditoria = _credencial("app_auditoria")
    async with (
        tabla_temporal("migrador_auditoria") as tabla,
        conectar(app_auditoria, _base("bd_auditoria")) as conexion,
    ):
        await conexion.execute(f"INSERT INTO {tabla} VALUES (1, 'evento')")  # noqa: S608
        assert await conexion.fetchval(f"SELECT count(*) FROM {tabla}") == 1  # noqa: S608
        with pytest.raises(asyncpg.InsufficientPrivilegeError):
            await conexion.execute(f"UPDATE {tabla} SET dato = 'alterado'")  # noqa: S608
        with pytest.raises(asyncpg.InsufficientPrivilegeError):
            await conexion.execute(f"DELETE FROM {tabla}")  # noqa: S608


async def test_estadisticas_lee_eventos_pero_no_los_escribe() -> None:
    app_estadisticas = _credencial("app_estadisticas")
    async with (
        tabla_temporal("migrador_auditoria") as tabla,
        conectar(app_estadisticas, _base("bd_auditoria")) as conexion,
    ):
        assert await conexion.fetchval(f"SELECT count(*) FROM {tabla}") == 0  # noqa: S608
        with pytest.raises(asyncpg.InsufficientPrivilegeError):
            await conexion.execute(f"INSERT INTO {tabla} VALUES (1, 'x')")  # noqa: S608


async def test_auditoria_no_accede_a_las_tablas_de_estadisticas() -> None:
    app_auditoria = _credencial("app_auditoria")
    async with (
        tabla_temporal("migrador_estadisticas") as tabla,
        conectar(app_auditoria, _base("bd_auditoria")) as conexion,
    ):
        with pytest.raises(asyncpg.InsufficientPrivilegeError):
            await conexion.fetchval(f"SELECT count(*) FROM {tabla}")  # noqa: S608
