"""Aceptación, concurrencia, extensión de IJuego y compensación por el gateway."""

import asyncio
from collections.abc import AsyncIterator
from uuid import UUID, uuid4

import asyncpg
import httpx
import pytest

from tests.api.utilidades_i1 import jugador_activo
from tests.entorno import requiere_stack, url_gateway, variables

pytestmark = [pytest.mark.integracion, requiere_stack]


def _url_juego_prueba() -> str:
    return variables().get("URL_JUEGO_PRUEBA", "http://juego-prueba:8010")


@pytest.fixture
async def gateway() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        yield cliente


@pytest.fixture
async def base_juegos() -> AsyncIterator[asyncpg.Connection]:
    conexion = await asyncpg.connect(
        host="localhost",
        port=5434,
        user="app_orquestador",
        database="bd_juegos",
        password=variables()["CLAVE_APP_ORQUESTADOR"],
    )
    try:
        yield conexion
    finally:
        await conexion.close()


async def _cuenta(
    gateway: httpx.AsyncClient,
    paquetes: tuple[int, ...] = (),
) -> tuple[dict[str, str], str, int]:
    _, cabecera = await jugador_activo(gateway, permitir_verificacion_diferida=True)
    disponibles = (await gateway.get("/api/billetera/paquetes", headers=cabecera)).json()
    for cantidad in paquetes:
        id_paquete = next(p["id_paquete"] for p in disponibles if p["cantidad_fichas"] == cantidad)
        compra = await gateway.post(
            "/api/billetera/compras", headers=cabecera, json={"id_paquete": id_paquete}
        )
        assert compra.status_code == 201, compra.text
    sesion = await gateway.post("/api/juegos/sesiones", headers=cabecera)
    assert sesion.status_code == 200, sesion.text
    return cabecera, sesion.json()["id_sesion"], sum(paquetes) + 150


async def _juego(base: asyncpg.Connection, ruta: str) -> str:
    juego, config = uuid4(), uuid4()
    await base.execute(
        "INSERT INTO juego VALUES ($1, $2, 'maquina', $3, true)",
        juego,
        f"Juego {juego.hex[:8]}",
        ruta,
    )
    await base.execute(
        "INSERT INTO configuracion_juego VALUES ($1, $2, 10, 500, 1, now(), true)",
        config,
        juego,
    )
    return str(juego)


def _apuesta(sesion: str, juego: str, monto: int) -> dict[str, str | int]:
    return {"id_partida": str(uuid4()), "id_sesion": sesion, "id_juego": juego, "monto": monto}


async def test_pa04_y_cpr08_premio_mixto_idempotente(
    gateway: httpx.AsyncClient,
    base_juegos: asyncpg.Connection,
) -> None:
    cabecera, sesion, saldo = await _cuenta(gateway, (500,))
    juego = await _juego(base_juegos, _url_juego_prueba())
    entrada = _apuesta(sesion, juego, 200)
    for _ in range(2):
        tirada = await gateway.post("/api/juegos/apuestas", headers=cabecera, json=entrada)
        assert tirada.status_code == 200, tirada.text
        datos = tirada.json()
        assert datos["resultado"] == ["7", "7", "7"]
        assert datos["premio"] == 10_000
        assert datos["saldo"]["saldo_promocional"] == 7_500
        assert datos["saldo"]["apostado_hoy"] == 50
        assert datos["saldo"]["saldo_regular"] == saldo - 200 + 10_000 - 7_500
    historial = await gateway.get("/api/billetera/movimientos", headers=cabecera)
    tipos = [
        (m["tipo_transaccion"], m["tipo_ficha"], m["monto_fichas"])
        for m in historial.json()["movimientos"]
    ]
    assert tipos.count(("apuesta", "promocional", 150)) == 1
    assert tipos.count(("apuesta", "regular", 50)) == 1
    assert tipos.count(("premio", "promocional", 7500)) == 1
    assert tipos.count(("premio", "regular", 2500)) == 1


async def test_pa05_y_cpr03_rechazan_saldo_rango_premio_y_sesion_ajena(
    gateway: httpx.AsyncClient,
) -> None:
    cabecera, sesion, saldo = await _cuenta(gateway)
    otra, _, _ = await _cuenta(gateway)
    juego = str(UUID(int=1))
    for monto, codigo in ((501, "APUESTA_FUERA_DE_RANGO"), (151, "SALDO_INSUFICIENTE")):
        r = await gateway.post(
            "/api/juegos/apuestas", headers=cabecera, json=_apuesta(sesion, juego, monto)
        )
        assert r.status_code == 422 and r.json()["codigo"] == codigo, r.text
    for alteracion in ({"premio": 999}, {"id_usuario": str(uuid4())}, {"monto": "50"}):
        r = await gateway.post(
            "/api/juegos/apuestas", headers=cabecera, json=_apuesta(sesion, juego, 50) | alteracion
        )
        assert r.status_code == 422, r.text
    r = await gateway.post("/api/juegos/apuestas", headers=otra, json=_apuesta(sesion, juego, 50))
    assert r.status_code == 404, r.text
    assert (await gateway.get("/api/billetera/saldo", headers=cabecera)).json()[
        "saldo_total"
    ] == saldo


async def test_partida_anulada_devuelve_ambos_tipos_de_ficha(
    gateway: httpx.AsyncClient,
    base_juegos: asyncpg.Connection,
) -> None:
    cabecera, sesion, saldo = await _cuenta(gateway, (500,))
    juego = await _juego(base_juegos, f"{_url_juego_prueba()}/fallo")
    r = await gateway.post(
        "/api/juegos/apuestas", headers=cabecera, json=_apuesta(sesion, juego, 200)
    )
    assert r.status_code == 200 and r.json()["estado_partida"] == "anulada", r.text
    assert (await gateway.get("/api/billetera/saldo", headers=cabecera)).json()[
        "saldo_total"
    ] == saldo
    pagina = (await gateway.get("/api/billetera/movimientos", headers=cabecera)).json()
    assert {
        m["monto_fichas"] for m in pagina["movimientos"] if m["tipo_transaccion"] == "devolucion"
    } == {50, 150}


async def test_sesion_vencida_rechaza_apuesta_y_se_cierra(
    gateway: httpx.AsyncClient,
    base_juegos: asyncpg.Connection,
) -> None:
    cabecera, sesion, inicial = await _cuenta(gateway)
    await base_juegos.execute(
        "UPDATE sesion_juego SET fecha_inicio = now() - interval '121 minutes' "
        "WHERE id_sesion = $1",
        UUID(sesion),
    )
    r = await gateway.post(
        "/api/juegos/apuestas",
        headers=cabecera,
        json=_apuesta(sesion, str(UUID(int=1)), 50),
    )
    assert r.status_code == 422
    assert r.json()["codigo"] == "SESION_CERRADA"
    nueva = await gateway.post("/api/juegos/sesiones", headers=cabecera)
    assert nueva.status_code == 200
    assert nueva.json()["id_sesion"] != sesion
    assert (
        await base_juegos.fetchval(
            "SELECT estado_sesion FROM sesion_juego WHERE id_sesion = $1",
            UUID(sesion),
        )
        == "cerrada_limite"
    )
    assert (await gateway.get("/api/billetera/saldo", headers=cabecera)).json()[
        "saldo_total"
    ] == inicial


async def test_cp11_cpr03_cien_apuestas_concurrentes(
    gateway: httpx.AsyncClient, base_juegos: asyncpg.Connection
) -> None:
    cabecera, sesion, inicial = await _cuenta(gateway, (5000,))
    perfil = await gateway.get("/api/usuarios/yo", headers=cabecera)
    usuarios = await asyncpg.connect(
        host="localhost",
        port=5433,
        user="app_usuarios",
        database="bd_usuarios",
        password=variables()["CLAVE_APP_USUARIOS"],
    )
    try:
        await usuarios.execute(
            """
            WITH gasto AS (
                INSERT INTO transaccion
                    (id_transaccion, id_billetera, tipo_transaccion, tipo_ficha,
                     monto_fichas, saldo_resultante, fecha_transaccion)
                SELECT $2, id_billetera, 'apuesta', 'promocional',
                       saldo_promocional, 0, now() - interval '1 day'
                FROM billetera WHERE id_usuario = $1
                RETURNING id_billetera
            )
            UPDATE billetera SET saldo_promocional = 0
            WHERE id_billetera IN (SELECT id_billetera FROM gasto)
        """,
            UUID(perfil.json()["id_usuario"]),
            uuid4(),
        )
    finally:
        await usuarios.close()
    juego = await _juego(base_juegos, _url_juego_prueba())
    respuestas = await asyncio.gather(
        *[
            gateway.post("/api/juegos/apuestas", headers=cabecera, json=_apuesta(sesion, juego, 50))
            for _ in range(100)
        ]
    )
    exitos = [r.json() for r in respuestas if r.status_code == 200]
    assert len(exitos) == 40 and all(r["estado_partida"] == "cerrada" for r in exitos), [
        r.status_code for r in respuestas
    ]
    assert all(r.status_code == 200 or r.json()["codigo"] == "LIMITE_APUESTAS" for r in respuestas)
    saldo = (await gateway.get("/api/billetera/saldo", headers=cabecera)).json()
    historial = (
        await gateway.get("/api/billetera/movimientos", headers=cabecera, params={"tamano": 100})
    ).json()
    movimientos = historial["movimientos"]
    if historial["total"] > 100:
        pagina = await gateway.get(
            "/api/billetera/movimientos", headers=cabecera, params={"tamano": 100, "pagina": 2}
        )
        movimientos.extend(pagina.json()["movimientos"])
    assert len(movimientos) == historial["total"]
    assert (
        sum(
            (-1 if m["tipo_transaccion"] == "apuesta" else 1) * m["monto_fichas"]
            for m in movimientos
        )
        == saldo["saldo_total"]
    )
    consumo_regular = sum(
        m["monto_fichas"]
        for m in movimientos
        if m["tipo_transaccion"] == "apuesta" and m["tipo_ficha"] == "regular"
    )
    assert consumo_regular == 2000
    assert saldo["saldo_total"] == inicial - 150 - 2000 + sum(r["premio"] for r in exitos)
    assert min(saldo["saldo_regular"], saldo["saldo_promocional"]) >= 0
