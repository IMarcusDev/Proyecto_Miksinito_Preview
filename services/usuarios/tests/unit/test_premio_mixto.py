import pytest

from app.application.movimientos_juego import parte_promocional


@pytest.mark.parametrize(
    ("premio", "promocional", "apuesta", "esperado"),
    [
        (2500, 0, 50, 0),
        (2500, 50, 50, 2500),
        (101, 3, 10, 30),
        (250, 15, 25, 150),
    ],
)
def test_d03_parte_promocional_redondeada_hacia_abajo(
    premio: int,
    promocional: int,
    apuesta: int,
    esperado: int,
) -> None:
    assert parte_promocional(premio, promocional, apuesta) == esperado
