"""PA-06 y PA-07 por el gateway con billetera y límites persistentes."""

from datetime import datetime, timedelta
from uuid import UUID, uuid4

import httpx
import pytest

from tests.api.test_i2_apuestas import _apuesta, _cuenta
from tests.entorno import requiere_stack, url_gateway

pytestmark = [pytest.mark.integracion, requiere_stack]
RUTA = "/api/usuarios/juego-responsable"


async def test_limites_pausa_y_canje_idempotente() -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        jugador, sesion, _ = await _cuenta(cliente, (500,))
        r = await cliente.put(f"{RUTA}/limites/compras_diarias", headers=jugador, json={"valor": 1})
        assert r.status_code == 200, r.text
        assert r.json()["vigente"] == 1
        r = await cliente.put(f"{RUTA}/limites/compras_diarias", headers=jugador, json={"valor": 5})
        assert r.status_code == 200, r.text
        assert (r.json()["vigente"], r.json()["pendiente"]) == (1, 5)
        primer_plazo = r.json()["desde"]
        r = await cliente.put(f"{RUTA}/limites/compras_diarias", headers=jugador, json={"valor": 5})
        assert r.json()["desde"] == primer_plazo

        r = await cliente.post(f"{RUTA}/pausas", headers=jugador, json={"duracion": "24h"})
        assert r.status_code == 201, r.text
        fin = datetime.fromisoformat(r.json()["pausa_hasta"])
        assert timedelta(hours=23) < fin - datetime.now(fin.tzinfo) <= timedelta(hours=24)
        repetida = await cliente.post(f"{RUTA}/pausas", headers=jugador, json={"duracion": "7d"})
        assert repetida.status_code == 409
        proxima = await cliente.post("/api/juegos/sesiones", headers=jugador)
        assert proxima.json()["codigo"] == "CUENTA_EN_PAUSA"
        jugador_pausado = await cliente.get(RUTA, headers=jugador)
        assert jugador_pausado.json()["pausa_hasta"] == r.json()["pausa_hasta"]
        sorteo = await cliente.post(
            "/api/juegos/apuestas", headers=jugador, json=_apuesta(sesion, str(UUID(int=1)), 50)
        )
        assert sorteo.status_code == 422
        assert sorteo.json()["codigo"] == "CUENTA_EN_PAUSA"

        canje = {"id_canje": str(uuid4()), "cantidad_fichas": 100}
        primero = await cliente.post("/api/juegos/canjes", headers=jugador, json=canje)
        assert primero.status_code == 201, primero.text
        repetido = await cliente.post("/api/juegos/canjes", headers=jugador, json=canje)
        assert repetido.json() == primero.json()
        assert primero.json()["valor_simulado"] == "10.00"
        saldo = (await cliente.get("/api/billetera/saldo", headers=jugador)).json()
        assert (saldo["saldo_regular"], saldo["saldo_promocional"]) == (400, 150)
