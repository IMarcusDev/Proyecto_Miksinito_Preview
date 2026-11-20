"""Dependencias de FastAPI: composición de casos de uso y control de acceso."""

import secrets
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.salud import ComprobadorDependencia, ConsultarSalud
from app.application.seguridad import Rol, UsuarioAutenticado, ValidadorToken
from app.domain.errores import ErrorNoAutenticado, ErrorPermiso

# <bd>
from app.infrastructure.bd import ComprobadorBaseDatos, obtener_motor

# </bd>
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import CABECERA_TOKEN_SERVICIO
from app.infrastructure.seguridad import obtener_validador_jwt

_esquema_bearer = HTTPBearer(auto_error=False)


def obtener_comprobadores() -> list[ComprobadorDependencia]:
    """Dependencias cuya salud se informa en ``/salud``."""
    comprobadores: list[ComprobadorDependencia] = []
    # <bd>
    comprobadores.append(ComprobadorBaseDatos(obtener_motor()))
    # </bd>
    return comprobadores


def obtener_caso_salud(
    comprobadores: Annotated[list[ComprobadorDependencia], Depends(obtener_comprobadores)],
) -> ConsultarSalud:
    configuracion = obtener_configuracion()
    return ConsultarSalud(configuracion.nombre_servicio, configuracion.version, comprobadores)


def obtener_validador() -> ValidadorToken:
    return obtener_validador_jwt()


async def usuario_actual(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(_esquema_bearer)],
    validador: Annotated[ValidadorToken, Depends(obtener_validador)],
) -> UsuarioAutenticado:
    """Exige un JWT válido en ``Authorization: Bearer``."""
    if credenciales is None:
        raise ErrorNoAutenticado("Debes iniciar sesión para continuar.")
    return validador.validar(credenciales.credentials)


def requiere_roles(*roles: Rol) -> Callable[..., Awaitable[UsuarioAutenticado]]:
    """Restringe el endpoint a los roles indicados (Apéndice E)."""

    async def _verificar(
        usuario: Annotated[UsuarioAutenticado, Depends(usuario_actual)],
    ) -> UsuarioAutenticado:
        if usuario.rol not in roles:
            raise ErrorPermiso("Tu rol no tiene permiso para esta operación.")
        return usuario

    return _verificar


async def requiere_servicio_interno(
    token: Annotated[str | None, Header(alias=CABECERA_TOKEN_SERVICIO)] = None,
) -> None:
    """Restringe el endpoint a llamadas de otros microservicios."""
    esperado = obtener_configuracion().token_servicio
    if not esperado or not token or not secrets.compare_digest(token, esperado):
        raise ErrorPermiso("Operación reservada a servicios internos.", codigo="SOLO_SERVICIOS")
