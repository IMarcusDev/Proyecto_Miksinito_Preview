"""Composición de los casos de uso con sus adaptadores (inyección con ``Depends``)."""

from collections.abc import Callable
from datetime import UTC, datetime
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Request

from app.application.puertos import (
    Cifrador,
    EmisorTokens,
    FabricaUnidadDeTrabajo,
    HasherContrasenas,
    PublicadorAuditoria,
    Reloj,
    SegundoFactor,
    ServicioCorreo,
    ServicioIdentidad,
)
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
from app.infrastructure.bd import obtener_fabrica_sesiones
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import obtener_cliente_http
from app.infrastructure.repositorios import UnidadDeTrabajoSql


def ahora_utc() -> datetime:
    return datetime.now(UTC)


async def obtener_reloj() -> Reloj:
    return ahora_utc


async def obtener_unidad() -> FabricaUnidadDeTrabajo:
    fabrica = obtener_fabrica_sesiones()
    return lambda: UnidadDeTrabajoSql(fabrica)


@lru_cache
def obtener_cifrador() -> Cifrador:
    configuracion = obtener_configuracion()
    return CifradorFernet(configuracion.clave_cifrado_datos, configuracion.clave_hmac)


@lru_cache
def obtener_hasher() -> HasherContrasenas:
    return HasherBcrypt()


@lru_cache
def obtener_emisor() -> EmisorTokens:
    configuracion = obtener_configuracion()
    return EmisorJwt(
        configuracion.clave_privada_jwt(),
        configuracion.jwt_emisor,
        configuracion.jwt_minutos_sesion,
    )


@lru_cache
def obtener_segundo_factor() -> SegundoFactor:
    return TotpPyotp(obtener_configuracion().totp_emisor)


@lru_cache
def _circuito_identidad() -> CircuitBreaker:
    return CircuitBreaker()


def obtener_identidad() -> ServicioIdentidad:
    configuracion = obtener_configuracion()
    return ClienteIdentidadHttp(
        obtener_cliente_http(),
        configuracion.url_mock_identidad,
        configuracion.timeout_identidad_segundos,
        _circuito_identidad(),
    )


def obtener_correo() -> ServicioCorreo:
    configuracion = obtener_configuracion()
    return CorreoSmtp(
        configuracion.smtp_host, configuracion.smtp_puerto, configuracion.correo_remitente
    )


async def obtener_auditoria() -> PublicadorAuditoria:
    return PublicadorAuditoriaHttp(obtener_cliente_http(), obtener_configuracion().url_ms_auditoria)


async def ip_de(solicitud: Request) -> str:
    """IP del cliente (uvicorn aplica el X-Forwarded-For que fija el gateway)."""
    # Valor de auditoría cuando la solicitud no tiene dirección de cliente.
    return solicitud.client.host if solicitud.client else "0.0.0.0"  # noqa: S104  # nosec B104


Unidad = Annotated[FabricaUnidadDeTrabajo, Depends(obtener_unidad)]
Auditoria = Annotated[PublicadorAuditoria, Depends(obtener_auditoria)]
RelojDep = Annotated[Callable[[], datetime], Depends(obtener_reloj)]
CifradorDep = Annotated[Cifrador, Depends(obtener_cifrador)]
IpOrigen = Annotated[str, Depends(ip_de)]
