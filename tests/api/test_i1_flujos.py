"""Iteración 1 por el gateway: PA-01 a PA-03, CP-14, CP-R02, CP-R04 y CP-R05.

Requiere ``docker compose -f docker-compose.test.yml up`` y ``PRUEBAS_INTEGRACION=1``.
"""

import asyncio
import uuid
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta

import asyncpg
import httpx
import pytest

from tests.api.utilidades_i1 import (
    aspirante,
    codigo_de_correo,
    jugador_activo,
    sesion_con_totp,
)
from tests.entorno import requiere_stack, url_gateway, variables

pytestmark = [pytest.mark.integracion, requiere_stack]


@pytest.fixture
async def gateway() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        yield cliente


@pytest.fixture
async def bd_usuarios() -> AsyncIterator[asyncpg.Connection]:
    conexion = await asyncpg.connect(
        host="localhost",
        port=5433,
        user="app_usuarios",
        password=variables()["CLAVE_APP_USUARIOS"],
        database="bd_usuarios",
    )
    yield conexion
    await conexion.close()


async def _eventos(gateway: httpx.AsyncClient, **filtros: str) -> list[dict[str, object]]:
    auditor = await sesion_con_totp(gateway, "AUDITOR_PRUEBA")
    respuesta = await gateway.get(
        "/api/auditoria/eventos", params=filtros | {"tamano": "100"}, headers=auditor
    )
    assert respuesta.status_code == 200, respuesta.text
    eventos: list[dict[str, object]] = respuesta.json()["eventos"]
    return eventos


# ------------------------------------------------------------------ PA-01
async def test_pa01_aspirante_de_20_anios_queda_activo_con_150_promocionales(
    gateway: httpx.AsyncClient,
) -> None:
    datos, cabecera = await jugador_activo(gateway)

    saldo = await gateway.get("/api/billetera/saldo", headers=cabecera)

    assert saldo.json()["saldo_promocional"] == 150
    assert saldo.json()["saldo_regular"] == 0
    tipos = {e["tipo_evento"] for e in await _eventos(gateway, id_usuario=str(datos["id_usuario"]))}
    assert {"registro_aceptado", "activacion_cuenta", "bono_promocional", "acceso_exitoso"} <= tipos


# ------------------------------------------------------------------ PA-02
async def test_pa02_aspirante_de_17_anios_rechazado_y_auditado(gateway: httpx.AsyncClient) -> None:
    datos = aspirante() | {"cedula": "1723456784", "fecha_nacimiento": "2009-08-15"}

    respuesta = await gateway.post("/api/usuarios/registro", json=datos)

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "MENOR_DE_EDAD"
    assert respuesta.json()["regla"] == "RN-01"
    rechazos = await _eventos(gateway, tipo_evento="registro_rechazado")
    assert any(datos["correo"] in str(e["datos_nuevos"]) for e in rechazos)


async def test_pa02_cedula_ya_registrada_rechazada(gateway: httpx.AsyncClient) -> None:
    datos = aspirante()
    assert (await gateway.post("/api/usuarios/registro", json=datos)).status_code == 201

    otro = aspirante() | {"cedula": datos["cedula"]}
    respuesta = await gateway.post("/api/usuarios/registro", json=otro)

    assert respuesta.status_code == 409
    assert respuesta.json()["regla"] == "RN-03"


async def test_cp02_identidad_sin_respuesta_deja_la_cuenta_pendiente(
    gateway: httpx.AsyncClient,
) -> None:
    datos = aspirante() | {"cedula": "1745678902"}

    respuesta = await gateway.post("/api/usuarios/registro", json=datos)

    assert respuesta.status_code in (202, 409), respuesta.text  # 409 si ya se probó antes
    if respuesta.status_code == 202:
        assert respuesta.json()["estado_cuenta"] == "pendiente_verificacion"


async def test_cp03_codigo_incorrecto_y_correcto(gateway: httpx.AsyncClient) -> None:
    datos = aspirante()
    await gateway.post("/api/usuarios/registro", json=datos)
    codigo = await codigo_de_correo(str(datos["correo"]))
    incorrecto = "000000" if codigo != "000000" else "111111"

    fallido = await gateway.post(
        "/api/usuarios/activacion", json={"correo": datos["correo"], "codigo": incorrecto}
    )
    correcto = await gateway.post(
        "/api/usuarios/activacion", json={"correo": datos["correo"], "codigo": codigo}
    )

    assert fallido.json()["codigo"] == "CODIGO_INCORRECTO"
    assert "4 intentos" in fallido.json()["mensaje"]
    assert correcto.json()["saldo_promocional"] == 150


# ------------------------------------------------------------------ PA-03
async def _preparar_saldo(
    bd: asyncpg.Connection, id_usuario: str, compras_ayer: list[int], compras_hoy: int
) -> None:
    """Precondición de PA-03: compras previas registradas como transacciones (KPI-01)."""
    billetera = await bd.fetchrow(
        "SELECT id_billetera, saldo_regular FROM billetera WHERE id_usuario = $1",
        uuid.UUID(id_usuario),
    )
    saldo = billetera["saldo_regular"]
    ahora = datetime.now(UTC)
    for monto, fecha in [(m, ahora - timedelta(days=1)) for m in compras_ayer] + [
        (500, ahora) for _ in range(compras_hoy)
    ]:
        saldo += monto
        paquete = await bd.fetchval(
            "SELECT id_paquete FROM paquete_fichas WHERE cantidad_fichas = $1", monto
        )
        await bd.execute(
            "INSERT INTO transaccion (id_transaccion, id_billetera, id_paquete, tipo_transaccion,"
            " tipo_ficha, monto_fichas, valor_simulado, saldo_resultante, fecha_transaccion)"
            " VALUES ($1, $2, $3, 'compra', 'regular', $4, $5, $6, $7)",
            uuid.uuid4(),
            billetera["id_billetera"],
            paquete,
            monto,
            monto / 10,
            saldo,
            fecha,
        )
    await bd.execute(
        "UPDATE billetera SET saldo_regular = $1 WHERE id_billetera = $2",
        saldo,
        billetera["id_billetera"],
    )


async def _paquete(gateway: httpx.AsyncClient, cabecera: dict[str, str], cantidad: int) -> str:
    paquetes = (await gateway.get("/api/billetera/paquetes", headers=cabecera)).json()
    return str(next(p["id_paquete"] for p in paquetes if p["cantidad_fichas"] == cantidad))


async def test_pa03_compra_de_2500_con_12500_y_1_de_3_compras(
    gateway: httpx.AsyncClient, bd_usuarios: asyncpg.Connection
) -> None:
    datos, cabecera = await jugador_activo(gateway)
    # 10.000 comprados ayer + 500 hoy... no: 12.500 = 5.000 + 5.000 ayer + 2.500 hoy.
    await _preparar_saldo(bd_usuarios, str(datos["id_usuario"]), [5000, 5000], 0)
    primera = await gateway.post(
        "/api/billetera/compras",
        json={"id_paquete": await _paquete(gateway, cabecera, 2500)},
        headers=cabecera,
    )
    assert primera.json()["saldo"]["saldo_regular"] == 12500
    assert primera.json()["saldo"]["compras_hoy"] == 1

    compra = await gateway.post(
        "/api/billetera/compras",
        json={"id_paquete": await _paquete(gateway, cabecera, 2500)},
        headers=cabecera,
    )

    assert compra.status_code == 201
    assert compra.json()["saldo"]["saldo_regular"] == 15000
    assert compra.json()["valor_simulado"] == "250.00"
    movimientos = (await gateway.get("/api/billetera/movimientos", headers=cabecera)).json()
    assert movimientos["movimientos"][0]["valor_simulado"] == "250.00"
    compras = await _eventos(
        gateway, id_usuario=str(datos["id_usuario"]), tipo_evento="compra_fichas"
    )
    assert '"valor_simulado":"250.00"' in str(compras[0]["datos_nuevos"])
    assert compras[0]["ip_origen"]


async def test_pa03_con_3_de_3_compras_se_bloquea_hasta_las_00(
    gateway: httpx.AsyncClient, bd_usuarios: asyncpg.Connection
) -> None:
    datos, cabecera = await jugador_activo(gateway)
    await _preparar_saldo(bd_usuarios, str(datos["id_usuario"]), [], 3)

    respuesta = await gateway.post(
        "/api/billetera/compras",
        json={"id_paquete": await _paquete(gateway, cabecera, 2500)},
        headers=cabecera,
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["regla"] == "RN-09"
    assert "00:00" in respuesta.json()["mensaje"]


async def test_kpi01_compras_concurrentes_respetan_el_limite_y_el_saldo(
    gateway: httpx.AsyncClient, bd_usuarios: asyncpg.Connection
) -> None:
    datos, cabecera = await jugador_activo(gateway)
    cuerpo = {"id_paquete": await _paquete(gateway, cabecera, 500)}

    respuestas = await asyncio.gather(
        *(gateway.post("/api/billetera/compras", json=cuerpo, headers=cabecera) for _ in range(6))
    )

    assert sorted(r.status_code for r in respuestas) == [201, 201, 201, 422, 422, 422]
    saldo, suma = await bd_usuarios.fetchrow(
        "SELECT b.saldo_regular, coalesce(sum(t.monto_fichas), 0) FROM billetera b "
        "LEFT JOIN transaccion t ON t.id_billetera = b.id_billetera AND t.tipo_ficha = 'regular' "
        "WHERE b.id_usuario = $1 GROUP BY b.saldo_regular",
        uuid.UUID(str(datos["id_usuario"])),
    )
    assert saldo == suma == 1500


# ------------------------------------------------------------------ CP-R02 / CP-R04
async def test_cpr02_fuerza_bruta_bloquea_y_no_hay_contrasenas_en_claro(
    gateway: httpx.AsyncClient, bd_usuarios: asyncpg.Connection
) -> None:
    datos, _ = await jugador_activo(gateway)
    malo = {"correo": datos["correo"], "contrasena": "Equivocada2026"}

    estados = [
        (await gateway.post("/api/usuarios/sesion", json=malo)).status_code for _ in range(3)
    ]
    con_la_correcta = await gateway.post(
        "/api/usuarios/sesion", json={"correo": datos["correo"], "contrasena": datos["contrasena"]}
    )

    assert estados == [401, 401, 403]
    assert con_la_correcta.json()["codigo"] == "CUENTA_BLOQUEADA"
    hashes = await bd_usuarios.fetch("SELECT contrasena_hash FROM usuario")
    assert all(f["contrasena_hash"].startswith("$2b$") for f in hashes)
    assert not any("Ruleta2026segura" in f["contrasena_hash"] for f in hashes)


async def test_cpr04_cedula_cifrada_en_bd_y_enmascarada_en_la_api(
    gateway: httpx.AsyncClient, bd_usuarios: asyncpg.Connection
) -> None:
    datos, cabecera = await jugador_activo(gateway)

    fila = await bd_usuarios.fetchrow(
        "SELECT p.* FROM persona p JOIN usuario u ON u.id_persona = p.id_persona "
        "WHERE u.id_usuario = $1",
        uuid.UUID(str(datos["id_usuario"])),
    )
    perfil = await gateway.get("/api/usuarios/yo", headers=cabecera)

    cedula = str(datos["cedula"])
    assert cedula not in str(dict(fila))
    assert str(datos["fecha_nacimiento"]) not in str(dict(fila))
    assert perfil.json()["cedula_enmascarada"] == "******" + cedula[-4:]
    assert cedula not in perfil.text


# ------------------------------------------------------------------ CP-14 / CP-R05 / RN-21
async def test_cpr05_la_auditoria_no_se_modifica_desde_ningun_rol(
    gateway: httpx.AsyncClient,
) -> None:
    _, jugador = await jugador_activo(gateway)
    administrador = await sesion_con_totp(gateway, "ADMIN_PRUEBA")
    auditor = await sesion_con_totp(gateway, "AUDITOR_PRUEBA")
    evento = (await _eventos(gateway))[0]

    for cabecera in (jugador, administrador, auditor):
        for metodo in ("PUT", "PATCH", "DELETE"):
            respuesta = await gateway.request(
                metodo, f"/api/auditoria/eventos/{evento['id_evento']}", headers=cabecera
            )
            assert respuesta.status_code in (403, 404, 405), (metodo, respuesta.text)

    intento = await gateway.get("/api/auditoria/eventos", headers=administrador)
    assert intento.status_code == 403
    assert intento.json()["regla"] == "RN-21"
    verificacion = await gateway.get("/api/auditoria/verificacion", headers=auditor)
    assert verificacion.json()["integra"] is True


async def test_el_administrador_inicia_sesion_con_segundo_factor(
    gateway: httpx.AsyncClient,
) -> None:
    cabecera = await sesion_con_totp(gateway, "ADMIN_PRUEBA")

    perfil = await gateway.get("/api/usuarios/yo", headers=cabecera)

    assert perfil.json()["rol"] == "administrador"
    assert (await gateway.get("/api/billetera/saldo", headers=cabecera)).status_code == 403
