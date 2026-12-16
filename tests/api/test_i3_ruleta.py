"""Orquestador, ruleta europea y billetera a través del gateway."""

from uuid import uuid4

import httpx
import pytest

from tests.api.utilidades_i1 import jugador_activo
from tests.entorno import requiere_stack, url_gateway

pytestmark = [pytest.mark.integracion, requiere_stack]


async def test_ruleta_liquida_varias_apuestas_y_reintenta_la_misma_partida() -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        _, cabecera = await jugador_activo(cliente, permitir_verificacion_diferida=True)
        catalogo = (await cliente.get("/api/juegos/catalogo", headers=cabecera)).json()
        ruleta = next(j for j in catalogo if j["nombre_juego"] == "Ruleta europea")
        assert ruleta["habilitado"]
        sesion = await cliente.post("/api/juegos/sesiones", headers=cabecera)
        sesion.raise_for_status()
        entrada = {
            "id_partida": str(uuid4()),
            "id_sesion": sesion.json()["id_sesion"],
            "id_juego": ruleta["id_juego"],
            "monto": 75,
            "apuestas": [
                {"tipo": "pleno", "seleccion": "17", "monto": 25},
                {"tipo": "rojo_negro", "seleccion": "negro", "monto": 50},
            ],
        }
        invalida = await cliente.post(
            "/api/juegos/apuestas", headers=cabecera, json=entrada | {"monto": 76}
        )
        assert invalida.status_code == 422
        saldo = await cliente.get("/api/billetera/saldo", headers=cabecera)
        assert saldo.json()["saldo_total"] == 150

        tirada = await cliente.post("/api/juegos/apuestas", headers=cabecera, json=entrada)
        assert tirada.status_code == 200, tirada.text
        res = tirada.json()
        assert res["estado_partida"] == "cerrada"
        numero, color = res["resultado"]
        pagos = {a["tipo"]: a["premio"] for a in res["apuestas"]}
        assert pagos == {
            "pleno": 900 if numero == "17" else 0,
            "rojo_negro": 100 if color == "negro" else 0,
        }
        assert res["premio"] == sum(pagos.values())
        assert res["saldo"]["saldo_promocional"] == 75 + sum(pagos.values())

        reintento = await cliente.post("/api/juegos/apuestas", headers=cabecera, json=entrada)
        assert reintento.status_code == 200
        assert reintento.json() == res
        entrada["apuestas"][0]["seleccion"] = "18"
        alterada = await cliente.post("/api/juegos/apuestas", headers=cabecera, json=entrada)
        assert alterada.status_code == 409
