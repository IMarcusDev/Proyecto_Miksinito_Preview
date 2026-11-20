"""Caso de uso: consultar la salud del servicio y de sus dependencias."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Literal, Protocol

EstadoDependencia = Literal["ok", "error"]


class ComprobadorDependencia(Protocol):
    """Puerto: comprueba si una dependencia (base de datos, otro servicio) responde."""

    @property
    def nombre(self) -> str: ...

    async def comprobar(self) -> bool: ...


@dataclass(frozen=True)
class EstadoSalud:
    """Resultado de la consulta de salud."""

    servicio: str
    version: str
    dependencias: dict[str, EstadoDependencia] = field(default_factory=dict)

    @property
    def sano(self) -> bool:
        return all(estado == "ok" for estado in self.dependencias.values())

    @property
    def estado(self) -> Literal["ok", "degradado"]:
        return "ok" if self.sano else "degradado"


class ConsultarSalud:
    """Comprueba cada dependencia; un fallo en una no impide comprobar las demás."""

    def __init__(
        self, servicio: str, version: str, comprobadores: Sequence[ComprobadorDependencia]
    ) -> None:
        self._servicio = servicio
        self._version = version
        self._comprobadores = comprobadores

    async def ejecutar(self) -> EstadoSalud:
        dependencias: dict[str, EstadoDependencia] = {}
        for comprobador in self._comprobadores:
            try:
                sano = await comprobador.comprobar()
            except Exception:
                sano = False
            dependencias[comprobador.nombre] = "ok" if sano else "error"
        return EstadoSalud(self._servicio, self._version, dependencias)
