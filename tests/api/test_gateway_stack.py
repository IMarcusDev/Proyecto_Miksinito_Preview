"""API end-to-end: el gateway enruta a cada servicio del stack levantado.

Requiere ``docker compose -f docker-compose.test.yml up`` y ``PRUEBAS_INTEGRACION=1``.
"""

from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from tests.entorno import RAIZ, requiere_stack, url_gateway

pytestmark = [pytest.mark.integracion, requiere_stack]

SERVICIOS = {
    "ms-usuarios",
    "ms-orquestador",
    "ms-tragamonedas",
    "ms-ruleta",
    "ms-blackjack",
    "ms-auditoria",
    "ms-estadisticas",
    "mock-identidad",
}
CON_BD = {"ms-usuarios", "ms-orquestador", "ms-auditoria", "ms-estadisticas"}


@pytest.fixture
async def gateway() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(base_url=url_gateway(), timeout=10) as cliente:
        yield cliente


def _token(clave_privada: bytes | str, rol: str = "jugador") -> str:
    ahora = datetime.now(UTC)
    datos = {"sub": "u-1", "rol": rol, "iss": "ms-usuarios", "iat": ahora}
    datos["exp"] = ahora + timedelta(minutes=5)
    return jwt.encode(datos, clave_privada, algorithm="RS256")


async def test_todos_los_servicios_estan_sanos_con_su_bd(gateway: httpx.AsyncClient) -> None:
    respuesta = await gateway.get("/api/salud")

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "ok"
    assert set(cuerpo["servicios"]) == SERVICIOS
    for nombre in CON_BD:
        assert cuerpo["servicios"][nombre]["dependencias"] == {"bd": "ok"}, nombre


async def test_el_gateway_propaga_el_id_de_solicitud(gateway: httpx.AsyncClient) -> None:
    respuesta = await gateway.get("/api/salud", headers={"X-Request-ID": "e2e-0000-0001"})

    assert respuesta.headers["X-Request-ID"] == "e2e-0000-0001"


async def test_ruta_privada_sin_sesion_responde_401(gateway: httpx.AsyncClient) -> None:
    respuesta = await gateway.get("/api/billetera/saldo")

    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "NO_AUTENTICADO"


async def test_token_firmado_por_otra_clave_se_rechaza(gateway: httpx.AsyncClient) -> None:
    ajena = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = ajena.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )

    respuesta = await gateway.get(
        "/api/billetera/saldo", headers={"Authorization": f"Bearer {_token(pem)}"}
    )

    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "TOKEN_INVALIDO"


@pytest.mark.parametrize(
    ("prefijo", "servicio"),
    [
        ("usuarios", "ms-usuarios"),
        ("billetera", "ms-usuarios"),
        ("juegos", "ms-orquestador"),
        ("auditoria", "ms-auditoria"),
        ("estadisticas", "ms-estadisticas"),
    ],
)
async def test_el_gateway_llega_a_cada_servicio(
    gateway: httpx.AsyncClient, prefijo: str, servicio: str
) -> None:
    """Con un JWT válido, la solicitud atraviesa el gateway y la responde el servicio destino.

    En la I0 no hay endpoints de negocio: el servicio responde 404 con el formato común,
    lo que demuestra que el enrutamiento llegó hasta él (el gateway respondería 401 o 503).
    """
    privada = (RAIZ / "secretos" / "jwt_privada.pem").read_bytes()

    respuesta = await gateway.get(
        f"/api/{prefijo}/inexistente",
        headers={"Authorization": f"Bearer {_token(privada, rol='administrador')}"},
    )

    assert respuesta.status_code == 404, f"{servicio}: {respuesta.text}"
    assert respuesta.json()["codigo"] == "RUTA_NO_ENCONTRADA"
    assert "/api/" not in respuesta.json()["mensaje"], "respondió el gateway, no el servicio"


async def test_prefijo_no_publicado_responde_404(gateway: httpx.AsyncClient) -> None:
    respuesta = await gateway.get("/api/tragamonedas/girar")

    assert respuesta.status_code == 404
