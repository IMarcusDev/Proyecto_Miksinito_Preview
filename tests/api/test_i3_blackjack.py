"""Blackjack público, ocultación de la banca y devolución al cerrar la sesión."""

from uuid import uuid4

import httpx
import pytest

from tests.api.utilidades_i1 import jugador_activo
from tests.entorno import requiere_stack, url_gateway

pytestmark = [pytest.mark.integracion, requiere_stack]


async def test_blackjack_interrumpido_devuelve_apuesta_y_no_expone_el_mazo() -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        _, cabecera = await jugador_activo(cliente, permitir_verificacion_diferida=True)
        catalogo = (await cliente.get("/api/juegos/catalogo", headers=cabecera)).json()
        juego = next(j for j in catalogo if j["nombre_juego"] == "Blackjack")
        sesion = await cliente.post("/api/juegos/sesiones", headers=cabecera)
        sesion.raise_for_status()
        id_sesion = sesion.json()["id_sesion"]
        for _ in range(6):
            id_partida = str(uuid4())
            saldo = await cliente.get("/api/billetera/saldo", headers=cabecera)
            inicial = saldo.json()["saldo_total"]
            r = await cliente.post(
                "/api/juegos/apuestas",
                headers=cabecera,
                json={
                    "id_partida": id_partida,
                    "id_sesion": id_sesion,
                    "id_juego": juego["id_juego"],
                    "monto": 25,
                },
            )
            assert r.status_code == 200, r.text
            assert "mazo" not in r.text
            res = r.json()
            if res["estado_partida"] == "en_curso":
                break
        else:
            pytest.fail("No se repartió una mano con turno del jugador en seis intentos")

        assert len(res["mano"]["banca"]) == 1
        assert res["mano"]["puntos_banca"] is None
        assert res["saldo"]["saldo_promocional"] == inicial - 25
        intento = await cliente.post(
            f"/api/juegos/partidas/{id_partida}/acciones",
            headers=cabecera,
            json={
                "accion": "plantarse",
                "revision": 99,
            },
        )
        assert intento.status_code == 409

        canje = await cliente.post(
            "/api/juegos/canjes",
            headers=cabecera,
            json={"id_canje": str(uuid4()), "cantidad_fichas": 100},
        )
        assert canje.json()["codigo"] == "PARTIDA_EN_CURSO"

        cierre = await cliente.delete(f"/api/juegos/sesiones/{id_sesion}", headers=cabecera)
        assert cierre.status_code == 204
        anulada = await cliente.get(f"/api/juegos/partidas/{id_partida}", headers=cabecera)
        assert anulada.status_code == 200, anulada.text
        assert anulada.json()["estado_partida"] == "anulada"
        assert anulada.json()["mano"] is None
        assert anulada.json()["saldo"]["saldo_promocional"] == inicial
