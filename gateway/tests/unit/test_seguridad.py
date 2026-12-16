"""Pruebas de la validación de JWT y del control de acceso por rol."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated, Any

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import Depends, FastAPI

from app.api.dependencias import obtener_validador, requiere_roles, requiere_servicio_interno
from app.application.seguridad import UsuarioAutenticado
from app.domain.errores import ErrorNoAutenticado
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.seguridad import ValidadorJWT, obtener_validador_jwt

EMISOR = "ms-usuarios"


def _par_de_claves() -> tuple[str, str]:
    privada = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem_privada = privada.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    pem_publica = (
        privada.public_key()
        .public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
        .decode()
    )
    return pem_privada, pem_publica


PRIVADA, PUBLICA = _par_de_claves()
OTRA_PRIVADA, _ = _par_de_claves()


def _token(privada: str = PRIVADA, *, minutos: int = 5, **cambios: Any) -> str:
    ahora = datetime.now(UTC)
    datos: dict[str, Any] = {
        "sub": "6f1c1d1e-0000-4000-8000-000000000001",
        "rol": "jugador",
        "iss": EMISOR,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=minutos),
    }
    datos.update(cambios)
    return jwt.encode(datos, privada, algorithm="RS256")


@pytest.fixture
def validador() -> ValidadorJWT:
    return ValidadorJWT(PUBLICA, "RS256", EMISOR)


def test_token_valido_devuelve_el_usuario(validador: ValidadorJWT) -> None:
    usuario = validador.validar(_token())

    assert usuario == UsuarioAutenticado(
        "6f1c1d1e-0000-4000-8000-000000000001", "jugador", usuario.emitido
    )
    assert usuario.emitido is not None


@pytest.mark.parametrize(
    ("token", "codigo"),
    [
        (_token(minutos=-1), "TOKEN_EXPIRADO"),
        (_token(OTRA_PRIVADA), "TOKEN_INVALIDO"),
        (_token(iss="otro-emisor"), "TOKEN_INVALIDO"),
        (_token(rol="superusuario"), "TOKEN_INVALIDO"),
        ("no-es-un-jwt", "TOKEN_INVALIDO"),
    ],
)
def test_token_rechazado(validador: ValidadorJWT, token: str, codigo: str) -> None:
    with pytest.raises(ErrorNoAutenticado) as error:
        validador.validar(token)

    assert error.value.codigo == codigo


def test_sin_clave_publica_la_autenticacion_no_esta_configurada() -> None:
    with pytest.raises(ErrorNoAutenticado) as error:
        ValidadorJWT("", "RS256", EMISOR).validar(_token())

    assert error.value.codigo == "AUTENTICACION_NO_CONFIGURADA"


def test_clave_publica_desde_archivo_o_variable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("JWT_CLAVE_PUBLICA", "linea1\\nlinea2")
    assert obtener_configuracion().clave_publica_jwt() == "linea1\nlinea2"

    archivo = tmp_path / "publica.pem"
    archivo.write_text(PUBLICA, encoding="utf-8")
    monkeypatch.setenv("JWT_CLAVE_PUBLICA_ARCHIVO", str(archivo))
    obtener_configuracion.cache_clear()
    obtener_validador_jwt.cache_clear()

    assert obtener_configuracion().clave_publica_jwt() == PUBLICA
    assert obtener_validador_jwt().validar(_token()).rol == "jugador"
    obtener_validador_jwt.cache_clear()


@pytest.fixture
def app_protegida(app: FastAPI) -> FastAPI:
    async def solo_auditor(
        usuario: Annotated[UsuarioAutenticado, Depends(requiere_roles("auditor_cumplimiento"))],
    ) -> dict[str, str]:
        return {"id_usuario": usuario.id_usuario}

    async def interno(_: Annotated[None, Depends(requiere_servicio_interno)]) -> dict[str, bool]:
        return {"ok": True}

    app.add_api_route("/prueba/auditoria", solo_auditor)
    app.add_api_route("/prueba/interno", interno)
    app.dependency_overrides[obtener_validador] = lambda: ValidadorJWT(PUBLICA, "RS256", EMISOR)
    return app


@pytest.mark.usefixtures("app_protegida")
async def test_endpoint_protegido_exige_token(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/prueba/auditoria")

    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "NO_AUTENTICADO"


@pytest.mark.usefixtures("app_protegida")
async def test_endpoint_protegido_rechaza_otro_rol(cliente: httpx.AsyncClient) -> None:
    cabecera = {"Authorization": f"Bearer {_token(rol='administrador')}"}

    respuesta = await cliente.get("/prueba/auditoria", headers=cabecera)

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "PERMISO_DENEGADO"


@pytest.mark.usefixtures("app_protegida")
async def test_endpoint_protegido_acepta_el_rol_permitido(cliente: httpx.AsyncClient) -> None:
    cabecera = {"Authorization": f"Bearer {_token(rol='auditor_cumplimiento')}"}

    respuesta = await cliente.get("/prueba/auditoria", headers=cabecera)

    assert respuesta.status_code == 200


@pytest.mark.usefixtures("app_protegida")
async def test_endpoint_interno_exige_el_token_de_servicio(
    cliente: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TOKEN_SERVICIO", "secreto-interno")
    obtener_configuracion.cache_clear()

    sin_token = await cliente.get("/prueba/interno")
    token_erroneo = await cliente.get("/prueba/interno", headers={"X-Token-Servicio": "otro"})
    correcto = await cliente.get("/prueba/interno", headers={"X-Token-Servicio": "secreto-interno"})

    assert sin_token.status_code == 403
    assert token_erroneo.json()["codigo"] == "SOLO_SERVICIOS"
    assert correcto.status_code == 200
