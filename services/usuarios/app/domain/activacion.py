"""Código de activación de la cuenta (RN-04)."""

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.domain.errores import ErrorReglaNegocio

DIGITOS_CODIGO = 6
VIGENCIA_CODIGO = timedelta(minutes=15)
INTENTOS_MAXIMOS_CODIGO = 5
BONO_ACTIVACION = 150


def generar_codigo() -> str:
    """Código numérico de 6 dígitos con generación criptográficamente segura."""
    return f"{secrets.randbelow(10**DIGITOS_CODIGO):0{DIGITOS_CODIGO}d}"


@dataclass
class EstadoCodigo:
    fecha_expiracion: datetime
    intentos_codigo: int
    utilizado: bool

    def verificar_disponible(self, ahora: datetime) -> None:
        """Rechaza un código usado, vencido o con los 5 intentos agotados."""
        if self.utilizado:
            raise ErrorReglaNegocio(
                "Este código ya fue utilizado. Solicita uno nuevo.",
                codigo="CODIGO_UTILIZADO",
                regla="RN-04",
            )
        if ahora >= self.fecha_expiracion:
            raise ErrorReglaNegocio(
                "El código venció. Solicita uno nuevo.", codigo="CODIGO_VENCIDO", regla="RN-04"
            )
        if self.intentos_codigo >= INTENTOS_MAXIMOS_CODIGO:
            raise ErrorReglaNegocio(
                "Agotaste los 5 intentos de este código. Solicita uno nuevo.",
                codigo="CODIGO_AGOTADO",
                regla="RN-04",
            )

    def registrar_intento_fallido(self) -> int:
        """Suma un intento y devuelve los que quedan."""
        self.intentos_codigo += 1
        return max(0, INTENTOS_MAXIMOS_CODIGO - self.intentos_codigo)
