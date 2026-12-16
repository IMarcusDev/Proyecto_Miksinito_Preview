"""Puntuación y reparto de una baraja de blackjack (D-04)."""

from secrets import SystemRandom

PALOS = "♠♥♦♣"
RANGOS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
VALORES = {rango: min(indice, 10) for indice, rango in enumerate(RANGOS, 1)}
AZAR = SystemRandom()


def barajar() -> list[str]:
    mazo = [rango + palo for rango in RANGOS for palo in PALOS]
    AZAR.shuffle(mazo)
    return mazo


def puntos(mano: list[str]) -> int:
    total = sum(VALORES[carta[:-1]] for carta in mano)
    if total <= 11 and any(carta.startswith("A") for carta in mano):
        return total + 10
    return total


def natural(mano: list[str]) -> bool:
    return len(mano) == 2 and puntos(mano) == 21
