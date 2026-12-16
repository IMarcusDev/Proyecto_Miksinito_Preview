"""Utilidades de las pruebas de la Iteración 1 contra el stack levantado."""

import asyncio
import re
import secrets
from datetime import date

import httpx
import pyotp

from tests.entorno import variables

URL_MAILPIT = "http://localhost:8025"


def digito_verificador(nueve: str) -> int:
    suma = 0
    for i, digito in enumerate(nueve):
        producto = int(digito) * (2 if i % 2 == 0 else 1)
        suma += producto - 9 if producto > 9 else producto
    return (10 - suma % 10) % 10


def cedula_sintetica() -> str:
    """Cédula válida de Guayas (09): el mock de identidad la confirma con cualquier fecha."""
    nueve = "09" + str(secrets.randbelow(6)) + f"{secrets.randbelow(10**6):06d}"
    return nueve + str(digito_verificador(nueve))


def hace_anios(anios: int) -> date:
    hoy = date.today()
    return hoy.replace(year=hoy.year - anios, day=min(hoy.day, 28))


def aspirante(anios: int = 20) -> dict[str, object]:
    sufijo = secrets.token_hex(4)
    return {
        "nombres": "Ana",
        "apellidos": "Torres",
        "cedula": cedula_sintetica(),
        "fecha_nacimiento": hace_anios(anios).isoformat(),
        "correo": f"ana.{sufijo}@correo.ec",
        "nombre_usuario": f"ana.{sufijo}",
        "contrasena": "Ruleta2026segura",
        "consentimiento_datos": True,
    }


async def codigo_de_correo(correo: str, intentos: int = 30) -> str:
    """Lee el último código de activación enviado a ``correo`` en Mailpit."""
    url = variables().get("URL_MAILPIT", URL_MAILPIT)
    async with httpx.AsyncClient(base_url=url, timeout=5) as mailpit:
        for _ in range(intentos):
            respuesta = await mailpit.get("/api/v1/search", params={"query": f'to:"{correo}"'})
            mensajes = respuesta.json().get("messages", [])
            if mensajes:
                coincidencia = re.match(r"(\d{6})", mensajes[0]["Subject"])
                if coincidencia:
                    return coincidencia.group(1)
            await asyncio.sleep(0.5)
    raise AssertionError(f"No llegó el código a {correo}")


async def jugador_activo(
    gateway: httpx.AsyncClient,
    *,
    permitir_verificacion_diferida: bool = False,
) -> tuple[dict[str, object], dict[str, str]]:
    """Registra, activa e inicia sesión; devuelve los datos y la cabecera Authorization."""
    datos = aspirante()
    registro = await gateway.post("/api/usuarios/registro", json=datos)
    estados = (201, 202) if permitir_verificacion_diferida else (201,)
    assert registro.status_code in estados, registro.text
    intentos = 90 if registro.status_code == 202 else 30
    codigo = await codigo_de_correo(str(datos["correo"]), intentos=intentos)
    activacion = await gateway.post(
        "/api/usuarios/activacion", json={"correo": datos["correo"], "codigo": codigo}
    )
    assert activacion.status_code == 200, activacion.text
    sesion = await gateway.post(
        "/api/usuarios/sesion",
        json={"correo": datos["correo"], "contrasena": datos["contrasena"]},
    )
    assert sesion.status_code == 200, sesion.text
    datos["id_usuario"] = sesion.json()["usuario"]["id_usuario"]
    return datos, {"Authorization": f"Bearer {sesion.json()['token_acceso']}"}


async def sesion_con_totp(gateway: httpx.AsyncClient, prefijo: str) -> dict[str, str]:
    """Inicia sesión como ADMIN_PRUEBA o AUDITOR_PRUEBA con su segundo factor."""
    v = variables()
    credenciales = {"correo": v[f"{prefijo}_CORREO"], "contrasena": v[f"{prefijo}_CLAVE"]}
    primero = await gateway.post("/api/usuarios/sesion", json=credenciales)
    assert primero.json().get("segundo_factor_requerido") is True, primero.text
    codigo = pyotp.TOTP(v[f"{prefijo}_TOTP"]).now()
    segundo = await gateway.post(
        "/api/usuarios/sesion", json=credenciales | {"codigo_totp": codigo}
    )
    assert segundo.status_code == 200, segundo.text
    return {"Authorization": f"Bearer {segundo.json()['token_acceso']}"}
