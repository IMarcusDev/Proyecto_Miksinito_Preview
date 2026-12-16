"""Prepara cuentas sintéticas fuera de la ventana de medición de Locust."""

import asyncio
import json
from pathlib import Path

import httpx

from tests.api.utilidades_i1 import jugador_activo
from tests.entorno import url_gateway

USUARIOS = 50
PARTIDAS = 20
ARCHIVO = Path("reportes/jugadores-carga.json")


async def preparar() -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=20) as cliente:
        limite = asyncio.Semaphore(8)

        async def alta() -> dict[str, object]:
            async with limite:
                _, cabecera = await jugador_activo(cliente, permitir_verificacion_diferida=True)
                paquetes = await cliente.get("/api/billetera/paquetes", headers=cabecera)
                paquete = next(p for p in paquetes.json() if p["cantidad_fichas"] == 500)
                compra = await cliente.post(
                    "/api/billetera/compras",
                    headers=cabecera,
                    json={"id_paquete": paquete["id_paquete"]},
                )
                compra.raise_for_status()
                catalogo = await cliente.get("/api/juegos/catalogo", headers=cabecera)
                juego = next(j for j in catalogo.json() if j["nombre_juego"] == "Tragamonedas")
                sesion = await cliente.post("/api/juegos/sesiones", headers=cabecera)
                sesion.raise_for_status()
                return {
                    "cabecera": cabecera,
                    "juego": juego["id_juego"],
                    "sesion": sesion.json()["id_sesion"],
                }

        jugadores = await asyncio.gather(*(alta() for _ in range(USUARIOS)))
    await asyncio.to_thread(ARCHIVO.parent.mkdir, exist_ok=True)
    await asyncio.to_thread(ARCHIVO.write_text, json.dumps(jugadores), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(preparar())
