"""Caso de uso: salud agregada de todos los servicios (pantalla de estado y despliegue)."""

import asyncio
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Literal, Protocol


@dataclass(frozen=True)
class SaludServicio:
    """Estado de un servicio según su ``/salud``."""

    estado: Literal["ok", "degradado", "caido"]
    version: str | None = None
    dependencias: dict[str, str] = field(default_factory=dict)
    latencia_ms: float | None = None


class ConsultorSaludServicio(Protocol):
    """Puerto: consulta el ``/salud`` de un servicio por su URL base."""

    async def consultar(self, url_base: str) -> SaludServicio: ...


@dataclass(frozen=True)
class SaludAgregada:
    version_gateway: str
    servicios: dict[str, SaludServicio]

    @property
    def estado(self) -> Literal["ok", "degradado"]:
        sanos = all(salud.estado == "ok" for salud in self.servicios.values())
        return "ok" if sanos else "degradado"


class ConsultarSaludAgregada:
    """Consulta todos los servicios en paralelo; un servicio caído no bloquea a los demás."""

    def __init__(
        self, version_gateway: str, urls: Mapping[str, str], consultor: ConsultorSaludServicio
    ) -> None:
        self._version = version_gateway
        self._urls = urls
        self._consultor = consultor

    async def ejecutar(self) -> SaludAgregada:
        nombres = list(self._urls)
        resultados = await asyncio.gather(
            *(self._consultor.consultar(self._urls[nombre]) for nombre in nombres)
        )
        return SaludAgregada(self._version, dict(zip(nombres, resultados, strict=True)))
