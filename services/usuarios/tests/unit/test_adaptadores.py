"""Adaptadores reales de ms-usuarios (CP-R02, CP-R04, contrato IAuditoria)."""

import json
import uuid
from datetime import UTC, date, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path
from typing import Any

import httpx
import pyotp
import pytest
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from jsonschema import Draft202012Validator

from app.application.puertos import EventoAuditoria
from app.domain.errores import ErrorServicioExterno
from app.infrastructure import adaptadores
from app.infrastructure.adaptadores import (
    CifradorFernet,
    CircuitBreaker,
    ClienteIdentidadHttp,
    CorreoSmtp,
    EmisorJwt,
    HasherBcrypt,
    PublicadorAuditoriaHttp,
    TotpPyotp,
)
from app.infrastructure.seguridad import ValidadorJWT

AHORA = datetime(2026, 11, 20, 17, 0, tzinfo=UTC)


@pytest.fixture
def cifrador() -> CifradorFernet:
    return CifradorFernet(Fernet.generate_key().decode(), "clave-hmac-de-prueba")


def test_cpr04_la_cedula_se_cifra_y_no_es_legible(cifrador: CifradorFernet) -> None:
    cifrada = cifrador.cifrar("1712345675")

    assert "1712345675" not in cifrada
    assert cifrador.cifrar("1712345675") != cifrada  # IV aleatorio
    assert cifrador.descifrar(cifrada) == "1712345675"


def test_cpr04_el_hash_de_cedula_es_estable_y_depende_de_la_clave(cifrador: CifradorFernet) -> None:
    otro = CifradorFernet(Fernet.generate_key().decode(), "otra-clave")

    assert cifrador.hash_cedula("1712345675") == cifrador.hash_cedula("1712345675")
    assert cifrador.hash_cedula("1712345675") != otro.hash_cedula("1712345675")
    assert len(cifrador.hash_cedula("1712345675")) == 64


def test_el_hash_del_codigo_depende_del_usuario(cifrador: CifradorFernet) -> None:
    assert cifrador.hash_codigo(uuid.UUID(int=1), "123456") != cifrador.hash_codigo(
        uuid.UUID(int=2), "123456"
    )


def test_cifrado_sin_claves_no_arranca() -> None:
    with pytest.raises(RuntimeError):
        CifradorFernet("", "")


def test_descifrar_con_otra_clave_falla(cifrador: CifradorFernet) -> None:
    otro = CifradorFernet(Fernet.generate_key().decode(), "x")
    with pytest.raises(RuntimeError):
        otro.descifrar(cifrador.cifrar("dato"))


async def test_cpr02_bcrypt_con_sal_sin_texto_plano() -> None:
    hasher = HasherBcrypt(rondas=4)

    primero = await hasher.generar("Ruleta2026segura")
    segundo = await hasher.generar("Ruleta2026segura")

    assert primero.startswith("$2b$")
    assert primero != segundo
    assert "Ruleta2026segura" not in primero
    assert await hasher.verificar("Ruleta2026segura", primero)
    assert not await hasher.verificar("otra", primero)


def test_jwt_emitido_lo_valida_la_clave_publica() -> None:
    privada = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = privada.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    ).decode()
    publica = (
        privada.public_key()
        .public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        .decode()
    )
    ahora = datetime.now(UTC)

    token = EmisorJwt(pem, "ms-usuarios", 30).emitir(uuid.UUID(int=7), "jugador", ahora)

    usuario = ValidadorJWT(publica, "RS256", "ms-usuarios").validar(token.token)
    assert usuario.id_usuario == str(uuid.UUID(int=7))
    assert token.expira == ahora + timedelta(minutes=30)


def test_emitir_sin_clave_privada_falla() -> None:
    with pytest.raises(RuntimeError):
        EmisorJwt("", "ms-usuarios", 30).emitir(uuid.uuid4(), "jugador", AHORA)


def test_totp_verifica_el_codigo_vigente() -> None:
    totp = TotpPyotp("Casino Virtual")
    secreto = totp.nuevo_secreto()
    codigo = pyotp.TOTP(secreto).at(AHORA)

    assert totp.verificar(secreto, codigo, AHORA)
    assert not totp.verificar(secreto, "000000" if codigo != "000000" else "111111", AHORA)
    assert not totp.verificar("", codigo, AHORA)
    assert totp.uri(secreto, "admin@casino.ec").startswith("otpauth://totp/Casino%20Virtual:")


def test_circuit_breaker_abre_tras_fallas_seguidas() -> None:
    circuito = CircuitBreaker(umbral=2, espera=60)
    circuito.verificar_disponible("x")
    circuito.falla()
    circuito.exito()
    circuito.falla()
    circuito.verificar_disponible("x")
    circuito.falla()

    with pytest.raises(ErrorServicioExterno):
        circuito.verificar_disponible("x")


def _cliente(manejador: Any) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(manejador))


async def test_cliente_identidad_envia_cedula_y_fecha() -> None:
    recibido: dict[str, Any] = {}

    def manejador(solicitud: httpx.Request) -> httpx.Response:
        recibido.update(json.loads(solicitud.content))
        return httpx.Response(200, json={"coincide": True})

    cliente = ClienteIdentidadHttp(_cliente(manejador), "http://identidad/", 10, CircuitBreaker())
    resultado = await cliente.verificar("1712345675", date(2006, 5, 14))

    assert resultado.coincide
    assert recibido == {"cedula": "1712345675", "fecha_nacimiento": "2006-05-14"}


async def test_cliente_identidad_sin_respuesta_es_error_externo() -> None:
    def manejador(_: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("lento")

    circuito = CircuitBreaker(umbral=1, espera=60)
    cliente = ClienteIdentidadHttp(_cliente(manejador), "http://identidad", 10, circuito)

    with pytest.raises(ErrorServicioExterno):
        await cliente.verificar("1745678902", date(1990, 1, 1))
    with pytest.raises(ErrorServicioExterno, match="circuito abierto"):
        await cliente.verificar("1745678902", date(1990, 1, 1))


def _esquema_auditoria() -> dict[str, Any]:
    for carpeta in Path(__file__).resolve().parents:
        ruta = carpeta / "contracts" / "auditoria" / "registrar_evento.schema.json"
        if ruta.is_file():
            esquema: dict[str, Any] = json.loads(ruta.read_text(encoding="utf-8"))
            return esquema
    pytest.skip("contrato no encontrado")


@pytest.mark.contrato
async def test_el_publicador_cumple_el_contrato_de_iauditoria() -> None:
    enviados: list[dict[str, Any]] = []

    def manejador(solicitud: httpx.Request) -> httpx.Response:
        enviados.append(json.loads(solicitud.content))
        return httpx.Response(201, json={})

    publicador = PublicadorAuditoriaHttp(_cliente(manejador), "http://auditoria/")
    await publicador.publicar(
        EventoAuditoria(
            "compra_fichas",
            "Compra de 2500 fichas",
            "190.95.10.20",
            uuid.UUID(int=9),
            {"saldo_regular": 12500},
            {"saldo_regular": 15000, "valor_simulado": "250.00"},
        )
    )
    await publicador.publicar(EventoAuditoria("acceso_fallido", "x", "10.0.0.1"))

    validador = Draft202012Validator(_esquema_auditoria())
    for cuerpo in enviados:
        validador.validate(cuerpo)
    assert enviados[0]["id_usuario"] == str(uuid.UUID(int=9))


async def test_rf14_si_la_auditoria_falla_se_informa_para_revertir() -> None:
    publicador = PublicadorAuditoriaHttp(
        _cliente(lambda _: httpx.Response(503)), "http://auditoria"
    )

    with pytest.raises(ErrorServicioExterno) as error:
        await publicador.publicar(EventoAuditoria("acceso_exitoso", "x", "10.0.0.1"))

    assert error.value.codigo == "AUDITORIA_NO_DISPONIBLE"


async def test_correo_con_el_codigo(monkeypatch: pytest.MonkeyPatch) -> None:
    enviados: list[EmailMessage] = []

    async def enviar(mensaje: EmailMessage, **_: Any) -> None:
        enviados.append(mensaje)

    monkeypatch.setattr(adaptadores.aiosmtplib, "send", enviar)

    await CorreoSmtp("mailpit", 1025, "no-responder@casino.ec").enviar_codigo(
        "ana@correo.ec", "Ana", "482913"
    )

    assert enviados[0]["To"] == "ana@correo.ec"
    assert "482913" in enviados[0]["Subject"]
    assert "15 minutos" in enviados[0].get_content()
