"""Validación de JWT RS256 con la clave pública (defensa en profundidad, RNF-03).

Solo ms-usuarios posee la clave privada y emite tokens; los demás servicios y el gateway
validan firma, emisor, expiración y rol con la clave pública.
"""

from functools import lru_cache
from typing import cast

import jwt

from app.application.seguridad import ROLES, Rol, UsuarioAutenticado
from app.domain.errores import ErrorNoAutenticado
from app.infrastructure.configuracion import obtener_configuracion


class ValidadorJWT:
    """Adaptador del puerto ``ValidadorToken`` basado en PyJWT."""

    def __init__(self, clave_publica: str, algoritmo: str, emisor: str) -> None:
        self._clave_publica = clave_publica
        self._algoritmo = algoritmo
        self._emisor = emisor

    def validar(self, token: str) -> UsuarioAutenticado:
        if not self._clave_publica:
            raise ErrorNoAutenticado(
                "La autenticación aún no está configurada en este servicio.",
                codigo="AUTENTICACION_NO_CONFIGURADA",
            )
        try:
            datos = jwt.decode(
                token,
                self._clave_publica,
                algorithms=[self._algoritmo],
                issuer=self._emisor,
                options={"require": ["exp", "iat", "sub", "rol"]},
            )
        except jwt.ExpiredSignatureError as error:
            raise ErrorNoAutenticado(
                "La sesión expiró. Vuelve a iniciar sesión.", codigo="TOKEN_EXPIRADO"
            ) from error
        except jwt.InvalidTokenError as error:
            raise ErrorNoAutenticado(
                "El token de acceso no es válido.", codigo="TOKEN_INVALIDO"
            ) from error

        rol = datos["rol"]
        if rol not in ROLES:
            raise ErrorNoAutenticado(
                "El token contiene un rol desconocido.", codigo="TOKEN_INVALIDO"
            )
        return UsuarioAutenticado(
            id_usuario=str(datos["sub"]), rol=cast(Rol, rol), emitido=float(datos["iat"])
        )


@lru_cache
def obtener_validador_jwt() -> ValidadorJWT:
    """Validador único por proceso."""
    configuracion = obtener_configuracion()
    return ValidadorJWT(
        clave_publica=configuracion.clave_publica_jwt(),
        algoritmo=configuracion.jwt_algoritmo,
        emisor=configuracion.jwt_emisor,
    )
