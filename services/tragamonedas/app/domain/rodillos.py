"""Sorteo de tres rodillos independientes y tabla de pagos de la partida."""

from collections.abc import Mapping
from secrets import SystemRandom
from typing import Final

SIMBOLOS: Final = ("7", "BAR", "A", "K", "Q", "J")
_azar = SystemRandom()


def generar_resultado() -> tuple[str, str, str]:
    return _azar.choice(SIMBOLOS), _azar.choice(SIMBOLOS), _azar.choice(SIMBOLOS)


def calcular_premio(rodillos: tuple[str, str, str], monto: int, pagos: Mapping[str, int]) -> int:
    distintos = len(set(rodillos))
    if distintos == 1:
        return monto * pagos.get("-".join(rodillos), 0)
    if distintos == 2:
        return monto * pagos.get("par", 0)
    return 0
