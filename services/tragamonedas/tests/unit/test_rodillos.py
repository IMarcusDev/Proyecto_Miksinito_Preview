from collections import Counter
from itertools import product

from app.domain.rodillos import SIMBOLOS, calcular_premio, generar_resultado

PAGOS = {"7-7-7": 50, "BAR-BAR-BAR": 20, "A-A-A": 10, "K-K-K": 10, "Q-Q-Q": 2, "J-J-J": 2, "par": 2}


def test_cp08_tabla_completa_y_retorno_teorico() -> None:
    pagos = Counter(
        calcular_premio((a, b, c), 50, PAGOS) for a, b, c in product(SIMBOLOS, repeat=3)
    )
    assert pagos == {2500: 1, 1000: 1, 500: 2, 100: 92, 0: 120}


def test_cp08_frecuencia_por_rodillo() -> None:
    muestras = [generar_resultado() for _ in range(12_000)]
    esperado = len(muestras) / len(SIMBOLOS)
    for rodillo in zip(*muestras, strict=True):
        frecuencias = Counter(rodillo)
        assert frecuencias.keys() == set(SIMBOLOS)
        chi_cuadrado = sum((frecuencias[s] - esperado) ** 2 / esperado for s in SIMBOLOS)
        assert chi_cuadrado < 35
