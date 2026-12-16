"""Humo de entrega por HTTPS y comprobación de auditoría en restauraciones."""

import argparse
import asyncio
from uuid import uuid4

import httpx

from tests.api.utilidades_i1 import jugador_activo, sesion_con_totp
from tests.entorno import variables


async def verificar_entrega(restauracion: bool) -> None:
    async with httpx.AsyncClient(
        base_url=variables().get("URL_BASE", "https://localhost"),
        verify=False,  # noqa: S501  # Caddy usa una CA local en el stack efímero.
        timeout=30,
    ) as gateway:
        (await gateway.get("/")).raise_for_status()
        salud = (await gateway.get("/api/salud")).raise_for_status().json()
        assert salud["estado"] == "ok", salud

        if restauracion:
            cabecera = await sesion_con_totp(gateway, "AUDITOR_PRUEBA")
            cadena = (
                (await gateway.get("/api/auditoria/verificacion", headers=cabecera))
                .raise_for_status()
                .json()
            )
            assert cadena["integra"] and cadena["total_eventos"] > 1, cadena
            print(f"Cadena de auditoría íntegra tras restaurar: {cadena['total_eventos']} eventos")
            return

        _, cabecera = await jugador_activo(gateway, permitir_verificacion_diferida=True)
        paquetes = (
            (await gateway.get("/api/billetera/paquetes", headers=cabecera))
            .raise_for_status()
            .json()
        )
        paquete = next(p for p in paquetes if p["cantidad_fichas"] == 500)
        compra = await gateway.post(
            "/api/billetera/compras",
            headers=cabecera,
            json={"id_paquete": paquete["id_paquete"]},
        )
        assert compra.status_code == 201, compra.text
        assert compra.json()["saldo"]["saldo_regular"] == 500, compra.text

        catalogo = (
            (await gateway.get("/api/juegos/catalogo", headers=cabecera)).raise_for_status().json()
        )
        juego = next(j for j in catalogo if j["tipo_juego"] == "maquina" and j["habilitado"])
        sesion = (await gateway.post("/api/juegos/sesiones", headers=cabecera)).raise_for_status()
        partida = await gateway.post(
            "/api/juegos/apuestas",
            headers=cabecera,
            json={
                "id_partida": str(uuid4()),
                "id_sesion": sesion.json()["id_sesion"],
                "id_juego": juego["id_juego"],
                "monto": juego["apuesta_minima"],
            },
        )
        assert partida.status_code == 200 and partida.json()["estado_partida"] == "cerrada", (
            partida.text
        )
        print(
            "Humo HTTPS correcto: salud, portada, registro, activación, sesión, compra y partida."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--restauracion", action="store_true")
    asyncio.run(verificar_entrega(parser.parse_args().restauracion))
