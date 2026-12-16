"""Reglas de identidad del aspirante: cédula ecuatoriana (RN-02) y mayoría de edad (RN-01)."""

import re
from datetime import date

from app.domain.errores import ErrorReglaNegocio, ErrorValidacion

EDAD_MINIMA = 18
_SOLO_DIEZ_DIGITOS = re.compile(r"^\d{10}$")
_COEFICIENTES = (2, 1, 2, 1, 2, 1, 2, 1, 2)


def validar_cedula(cedula: str) -> None:
    """Formato (10 dígitos), provincia, tercer dígito de persona natural y dígito verificador
    por módulo 10. El orden de los errores sigue el orden de validación de RF-02."""
    if not _SOLO_DIEZ_DIGITOS.fullmatch(cedula):
        raise ErrorValidacion(
            "La cédula debe tener exactamente 10 dígitos.",
            codigo="CEDULA_FORMATO_INVALIDO",
            regla="RN-02",
        )
    provincia = int(cedula[:2])
    if not (1 <= provincia <= 24 or provincia == 30) or int(cedula[2]) >= 6:
        raise ErrorValidacion(
            "La cédula no corresponde a una persona natural ecuatoriana.",
            codigo="CEDULA_INVALIDA",
            regla="RN-02",
        )
    if int(cedula[9]) != digito_verificador(cedula[:9]):
        raise ErrorValidacion(
            "El dígito verificador de la cédula no es válido.",
            codigo="CEDULA_DIGITO_VERIFICADOR",
            regla="RN-02",
        )


def digito_verificador(nueve_digitos: str) -> int:
    suma = 0
    for digito, coeficiente in zip(nueve_digitos, _COEFICIENTES, strict=True):
        producto = int(digito) * coeficiente
        suma += producto - 9 if producto > 9 else producto
    return (10 - suma % 10) % 10


def enmascarar_cedula(ultimos_cuatro: str) -> str:
    """RNF-04: solo se muestran los 4 últimos dígitos."""
    return f"******{ultimos_cuatro}"


def edad_en(fecha_nacimiento: date, hoy: date) -> int:
    cumplio = (hoy.month, hoy.day) >= (fecha_nacimiento.month, fecha_nacimiento.day)
    return hoy.year - fecha_nacimiento.year - (0 if cumplio else 1)


def verificar_mayoria_de_edad(fecha_nacimiento: date, hoy: date) -> None:
    """RN-01: 18 años o más a la fecha del registro."""
    if fecha_nacimiento > hoy:
        raise ErrorValidacion(
            "La fecha de nacimiento no puede ser futura.", codigo="FECHA_NACIMIENTO_INVALIDA"
        )
    if edad_en(fecha_nacimiento, hoy) < EDAD_MINIMA:
        raise ErrorReglaNegocio(
            "Solo pueden registrarse personas de 18 años o más.",
            codigo="MENOR_DE_EDAD",
            regla="RN-01",
        )
