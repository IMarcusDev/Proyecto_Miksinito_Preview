"""PA-08 y PA-09 con los roles reales y los servicios del stack."""

import asyncpg
import httpx
import pytest

from tests.api.test_i2_apuestas import _juego, _url_juego_prueba
from tests.api.test_i2_apuestas import base_juegos as base_juegos
from tests.api.utilidades_i1 import jugador_activo, sesion_con_totp
from tests.entorno import requiere_stack, url_gateway

pytestmark = [pytest.mark.integracion, requiere_stack]


async def test_configuracion_versionada_publica_los_rangos(base_juegos: asyncpg.Connection) -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        administra = await sesion_con_totp(cliente, "ADMIN_PRUEBA")
        _, jugador = await jugador_activo(cliente, permitir_verificacion_diferida=True)
        juego = await _juego(base_juegos, _url_juego_prueba())
        config = {
            "version": 1,
            "habilitado": False,
            "apuesta_minima": 40,
            "apuesta_maxima": 400,
            "pagos": {},
        }
        ruta = f"/api/juegos/configuracion/{juego}"
        r = await cliente.put(ruta, headers=jugador, json=config)
        assert r.status_code == 403
        r = await cliente.put(ruta, headers=administra, json=config)
        assert r.status_code == 200 and r.json()["version"] == 2, r.text
        r = await cliente.put(ruta, headers=administra, json=config)
        assert r.status_code == 409
        r = await cliente.get("/api/juegos/catalogo", headers=jugador)
        publicado = next(fila for fila in r.json() if fila["id_juego"] == juego)
        assert (publicado["habilitado"], publicado["apuesta_minima"], publicado["version"]) == (
            False,
            40,
            2,
        )


async def test_administracion_revoca_tokens_y_muestra_estadisticas() -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        datos, jugador = await jugador_activo(cliente, permitir_verificacion_diferida=True)
        admin = await sesion_con_totp(cliente, "ADMIN_PRUEBA")
        ruta = "/api/usuarios/administracion/jugadores"
        r = await cliente.get(ruta, headers=admin, params={"buscar": datos["cedula"]})
        assert r.status_code == 200, r.text
        assert len(r.json()) == 1
        fila = r.json()[0]
        assert fila["cedula"] == f"******{str(datos['cedula'])[-4:]}"
        ruta_jugador = f"{ruta}/{fila['id_usuario']}"
        r = await cliente.patch(
            ruta_jugador, headers=admin, json={"accion": "suspender", "motivo": "Revisión"}
        )
        assert r.status_code == 200, r.text
        r = await cliente.get("/api/billetera/saldo", headers=jugador)
        assert (r.status_code, r.json()["codigo"]) == (401, "SESION_REVOCADA")
        r = await cliente.patch(
            ruta_jugador, headers=admin, json={"accion": "reactivar", "motivo": "Revisión cerrada"}
        )
        assert r.status_code == 200, r.text
        assert (await cliente.get("/api/billetera/saldo", headers=jugador)).status_code == 401
        r = await cliente.post(
            "/api/usuarios/sesion",
            json={"correo": datos["correo"], "contrasena": datos["contrasena"]},
        )
        assert r.status_code == 200, r.text
        nuevo = {"Authorization": f"Bearer {r.json()['token_acceso']}"}
        assert (await cliente.get("/api/billetera/saldo", headers=nuevo)).status_code == 200
        r = await cliente.get("/api/estadisticas/resumen", headers=admin, params={"dias": "7"})
        assert r.status_code == 200, r.text
        assert r.json()["usuarios_registrados"] >= 1
        assert (await cliente.get("/api/estadisticas/resumen", headers=nuevo)).status_code == 403


async def test_auditor_exporta_observa_y_verifica_sin_alterar_el_evento() -> None:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=30) as cliente:
        datos, _ = await jugador_activo(cliente, permitir_verificacion_diferida=True)
        auditor = await sesion_con_totp(cliente, "AUDITOR_PRUEBA")
        admin = await sesion_con_totp(cliente, "ADMIN_PRUEBA")
        ruta = "/api/auditoria"
        espera = await cliente.get(f"{ruta}/eventos", headers=auditor)
        assert espera.status_code == 200, espera.text
        evento = espera.json()["eventos"][0]
        r = await cliente.post(
            f"{ruta}/eventos/{evento['id_evento']}/observaciones",
            headers=auditor,
            json={"texto": "Evento revisado"},
        )
        assert r.status_code == 201, r.text
        filtros = {"tipo_evento": "observacion_auditoria"}
        csv = await cliente.get(f"{ruta}/reportes/csv", headers=auditor, params=filtros)
        assert csv.status_code == 200, csv.text
        assert "Evento revisado" in csv.text
        pdf = await cliente.get(f"{ruta}/reportes/pdf", headers=auditor, params=filtros)
        assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-1.4")
        bloqueo = await cliente.get(f"{ruta}/reportes/csv", headers=admin)
        assert bloqueo.status_code == 403
        filtros = {"id_usuario": datos["id_usuario"]}
        r = await cliente.get(f"{ruta}/eventos", headers=auditor, params=filtros)
        reporte = await cliente.get(f"{ruta}/reportes/csv", headers=auditor, params=filtros)
        assert reporte.status_code == 200 and r.json()["total"] > 0
        assert all(e["id_usuario"] == datos["id_usuario"] for e in r.json()["eventos"])
        assert all(e["id_evento"] in reporte.text for e in r.json()["eventos"])
        intento = await cliente.patch(
            f"/api/usuarios/administracion/jugadores/{datos['id_usuario']}",
            headers=auditor,
            json={"accion": "suspender", "motivo": "Prueba de permisos"},
        )
        assert intento.status_code == 403
        rechazado = await cliente.get(
            f"{ruta}/eventos", headers=auditor, params={"tipo_evento": "intento_no_autorizado"}
        )
        assert any(
            str(datos["id_usuario"]) in evento["datos_nuevos"]
            for evento in rechazado.json()["eventos"]
            if evento["datos_nuevos"]
        )
        verificacion = await cliente.get(f"{ruta}/verificacion", headers=auditor)
        assert verificacion.json()["integra"] is True
