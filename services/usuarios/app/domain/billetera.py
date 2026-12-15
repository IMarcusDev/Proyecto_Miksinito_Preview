"""Billetera, paquetes y límite diario de compras (RN-06 a RN-09)."""

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import Final
from zoneinfo import ZoneInfo

from app.domain.errores import ErrorReglaNegocio, ErrorValidacion

ZONA_ECUADOR = ZoneInfo("America/Guayaquil")
VALOR_FICHA: Final = Decimal("0.10")  # RN-07
PAQUETES_PERMITIDOS: Final = frozenset({500, 1000, 2500, 5000})  # RN-08


class TipoTransaccion(StrEnum):
    COMPRA = "compra"
    CANJE = "canje"
    BONO = "bono"
    APUESTA = "apuesta"
    PREMIO = "premio"
    DEVOLUCION = "devolucion"


class TipoFicha(StrEnum):
    REGULAR = "regular"
    PROMOCIONAL = "promocional"


def valor_simulado(cantidad_fichas: int) -> Decimal:
    """RN-07: 1 ficha = USD 0,10 simulados."""
    return (VALOR_FICHA * cantidad_fichas).quantize(Decimal("0.01"))


def validar_paquete(cantidad_fichas: int) -> None:
    if cantidad_fichas not in PAQUETES_PERMITIDOS:
        raise ErrorValidacion(
            "Solo se venden paquetes de 500, 1.000, 2.500 o 5.000 fichas.",
            codigo="PAQUETE_INVALIDO",
            regla="RN-08",
        )


@dataclass
class Billetera:
    saldo_regular: int
    saldo_promocional: int

    def acreditar(self, tipo_ficha: TipoFicha, monto: int) -> int:
        """Suma fichas y devuelve el saldo resultante de ese tipo."""
        if monto <= 0:
            raise ErrorValidacion("El monto debe ser positivo.", codigo="MONTO_INVALIDO")
        if tipo_ficha is TipoFicha.REGULAR:
            self.saldo_regular += monto
            return self.saldo_regular
        self.saldo_promocional += monto
        return self.saldo_promocional


def inicio_del_dia_ecuador(ahora: datetime) -> datetime:
    """00:00 de hoy en Ecuador, expresado en UTC (los límites diarios se reinician ahí)."""
    local = ahora.astimezone(ZONA_ECUADOR)
    return datetime.combine(local.date(), time.min, ZONA_ECUADOR).astimezone(UTC)


def proxima_medianoche_ecuador(ahora: datetime) -> datetime:
    return inicio_del_dia_ecuador(ahora) + timedelta(days=1)


def verificar_limite_compras(compras_hoy: int, limite: int, ahora: datetime) -> None:
    """RN-09: alcanzado el límite diario, las compras se bloquean hasta las 00:00 de Ecuador."""
    if compras_hoy >= limite:
        raise ErrorReglaNegocio(
            f"Alcanzaste tu límite de {limite} compras diarias. Podrás volver a comprar "
            "a las 00:00 (hora de Ecuador).",
            codigo="LIMITE_COMPRAS_ALCANZADO",
            regla="RN-09",
        )
