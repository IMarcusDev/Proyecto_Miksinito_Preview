"""Pruebas del límite de tasa por cliente."""

from app.infrastructure.limite_tasa import LimitadorTasa


class RelojFalso:
    def __init__(self) -> None:
        self.ahora = 1000.0

    def __call__(self) -> float:
        return self.ahora


def test_permite_hasta_el_limite_y_luego_rechaza() -> None:
    limitador = LimitadorTasa(3, 60, RelojFalso())

    resultados = [limitador.permitir("10.0.0.1") for _ in range(4)]

    assert resultados == [True, True, True, False]


def test_los_clientes_se_cuentan_por_separado() -> None:
    limitador = LimitadorTasa(1, 60, RelojFalso())

    assert limitador.permitir("10.0.0.1")
    assert limitador.permitir("10.0.0.2")
    assert not limitador.permitir("10.0.0.1")


def test_la_ventana_se_reinicia_y_purga_clientes_vencidos() -> None:
    reloj = RelojFalso()
    limitador = LimitadorTasa(1, 60, reloj)
    limitador.permitir("10.0.0.1")
    limitador.permitir("10.0.0.2")
    assert not limitador.permitir("10.0.0.1")

    reloj.ahora += 61

    assert limitador.permitir("10.0.0.1")
    assert "10.0.0.2" not in limitador._ventanas


def test_indica_cuanto_esperar_para_reintentar() -> None:
    reloj = RelojFalso()
    limitador = LimitadorTasa(1, 60, reloj)

    assert limitador.segundos_para_reintentar("10.0.0.1") == 0
    limitador.permitir("10.0.0.1")
    reloj.ahora += 50

    assert limitador.segundos_para_reintentar("10.0.0.1") == 11
