"""Estrategias de liquidación de la ruleta europea."""

from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from secrets import SystemRandom

ROJOS = frozenset({1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36})
EXTERNOS = frozenset(range(1, 37))
COBERTURAS: Mapping[str, Mapping[str, AbstractSet[int]]] = {
    "pleno": {str(n): {n} for n in range(37)},
    "docena": {str(n): set(range(12 * n - 11, 12 * n + 1)) for n in range(1, 4)},
    "columna": {str(n): set(range(n, 37, 3)) for n in range(1, 4)},
    "rojo_negro": {"rojo": ROJOS, "negro": EXTERNOS - ROJOS},
    "par_impar": {"par": set(range(2, 37, 2)), "impar": set(range(1, 37, 2))},
    "mitad": {"1-18": set(range(1, 19)), "19-36": set(range(19, 37))},
}
AZAR = SystemRandom()


def girar() -> int:
    return AZAR.randrange(37)


def color(numero: int) -> str:
    if numero == 0:
        return "verde"
    return "rojo" if numero in ROJOS else "negro"
