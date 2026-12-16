"""Puertos y modelos de autenticación compartidos por los casos de uso."""

from dataclasses import dataclass
from typing import Final, Literal, Protocol

Rol = Literal["jugador", "administrador", "auditor_cumplimiento"]
ROLES: Final[tuple[Rol, ...]] = ("jugador", "administrador", "auditor_cumplimiento")


@dataclass(frozen=True)
class UsuarioAutenticado:
    """Identidad extraída de un token válido."""

    id_usuario: str
    rol: Rol
    emitido: float | None = None


class ValidadorToken(Protocol):
    """Puerto: valida un token de acceso y devuelve la identidad del usuario."""

    def validar(self, token: str) -> UsuarioAutenticado: ...
