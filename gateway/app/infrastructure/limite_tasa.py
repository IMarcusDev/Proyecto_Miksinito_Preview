"""Límite de tasa básico por cliente con ventana fija (en memoria, una réplica del gateway)."""

import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache

from app.infrastructure.configuracion import obtener_configuracion


@dataclass
class _Ventana:
    inicio: float
    solicitudes: int


class LimitadorTasa:
    """Permite ``limite`` solicitudes por cliente en cada ventana de ``ventana_segundos``."""

    def __init__(
        self,
        limite: int,
        ventana_segundos: float = 60.0,
        reloj: Callable[[], float] = time.monotonic,
    ) -> None:
        self._limite = limite
        self._ventana = ventana_segundos
        self._reloj = reloj
        self._ventanas: dict[str, _Ventana] = {}

    def permitir(self, cliente: str) -> bool:
        ahora = self._reloj()
        ventana = self._ventanas.get(cliente)
        if ventana is None or ahora - ventana.inicio >= self._ventana:
            self._purgar(ahora)
            self._ventanas[cliente] = _Ventana(inicio=ahora, solicitudes=1)
            return True
        ventana.solicitudes += 1
        return ventana.solicitudes <= self._limite

    def segundos_para_reintentar(self, cliente: str) -> int:
        ventana = self._ventanas.get(cliente)
        if ventana is None:
            return 0
        return max(1, int(self._ventana - (self._reloj() - ventana.inicio)) + 1)

    def _purgar(self, ahora: float) -> None:
        """Descarta ventanas vencidas para que la memoria no crezca sin límite."""
        vencidas = [c for c, v in self._ventanas.items() if ahora - v.inicio >= self._ventana]
        for cliente in vencidas:
            del self._ventanas[cliente]


@lru_cache
def obtener_limitador() -> LimitadorTasa:
    return LimitadorTasa(obtener_configuracion().limite_tasa_por_minuto)
