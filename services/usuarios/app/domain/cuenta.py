"""Máquina de estados de la cuenta de usuario (Apéndice C) y política de contraseñas."""

import re
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Final

from app.domain.errores import ErrorConflicto, ErrorValidacion

INTENTOS_MAXIMOS = 3
DURACION_BLOQUEO = timedelta(minutes=15)
LONGITUD_MINIMA_CONTRASENA = 10


class EstadoCuenta(StrEnum):
    """Valores de ``usuario.estado_cuenta``."""

    PENDIENTE_VERIFICACION = "pendiente_verificacion"
    PENDIENTE_ACTIVACION = "pendiente_activacion"
    ACTIVA = "activa"
    BLOQUEADA = "bloqueada"
    PAUSADA = "pausada"
    SUSPENDIDA = "suspendida"
    RECHAZADA = "rechazada"


class EventoCuenta(StrEnum):
    VERIFICACION_APROBADA = "verificacion_aprobada"
    VERIFICACION_RECHAZADA = "verificacion_rechazada"
    CODIGO_VALIDO = "codigo_valido"
    ACCESO_FALLIDO_TERCERO = "acceso_fallido_tercero"
    FIN_BLOQUEO = "fin_bloqueo"
    SOLICITAR_PAUSA = "solicitar_pausa"
    FIN_PAUSA = "fin_pausa"
    SUSPENDER = "suspender"
    REACTIVAR = "reactivar"


E = EstadoCuenta
TRANSICIONES: Final[dict[tuple[EstadoCuenta, EventoCuenta], EstadoCuenta]] = {
    (E.PENDIENTE_VERIFICACION, EventoCuenta.VERIFICACION_APROBADA): E.PENDIENTE_ACTIVACION,
    (E.PENDIENTE_VERIFICACION, EventoCuenta.VERIFICACION_RECHAZADA): E.RECHAZADA,
    (E.PENDIENTE_ACTIVACION, EventoCuenta.CODIGO_VALIDO): E.ACTIVA,
    (E.ACTIVA, EventoCuenta.ACCESO_FALLIDO_TERCERO): E.BLOQUEADA,
    (E.BLOQUEADA, EventoCuenta.FIN_BLOQUEO): E.ACTIVA,
    (E.ACTIVA, EventoCuenta.SOLICITAR_PAUSA): E.PAUSADA,
    (E.PAUSADA, EventoCuenta.FIN_PAUSA): E.ACTIVA,
    (E.ACTIVA, EventoCuenta.SUSPENDER): E.SUSPENDIDA,
    (E.SUSPENDIDA, EventoCuenta.REACTIVAR): E.ACTIVA,
}


def transicionar(estado: EstadoCuenta, evento: EventoCuenta) -> EstadoCuenta:
    """Aplica una transición del diagrama de estados; cualquier otra se rechaza."""
    destino = TRANSICIONES.get((estado, evento))
    if destino is None:
        raise ErrorConflicto(
            f"La cuenta en estado '{estado}' no admite el evento '{evento}'.",
            codigo="TRANSICION_INVALIDA",
        )
    return destino


def bloqueo_vencido(bloqueo_hasta: datetime | None, ahora: datetime) -> bool:
    return bloqueo_hasta is not None and ahora >= bloqueo_hasta


def validar_contrasena(contrasena: str) -> None:
    """RNF-02: 10 o más caracteres, con letras y números."""
    if (
        len(contrasena) < LONGITUD_MINIMA_CONTRASENA
        or not re.search(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü]", contrasena)
        or not re.search(r"\d", contrasena)
    ):
        raise ErrorValidacion(
            "La contraseña debe tener al menos 10 caracteres e incluir letras y números.",
            codigo="CONTRASENA_DEBIL",
            regla="RNF-02",
        )
