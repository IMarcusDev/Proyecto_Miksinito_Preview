"""Fixtures comunes de las pruebas del servicio."""

import os
from collections.abc import AsyncIterator, Iterator

import httpx
import pytest
from fastapi import FastAPI

os.environ.setdefault("ENTORNO", "pruebas")
os.environ.setdefault("NIVEL_LOG", "WARNING")

from app.api.dependencias import obtener_comprobadores
from app.infrastructure.configuracion import obtener_configuracion
from app.main import crear_aplicacion


class ComprobadorFalso:
    """Doble de prueba del puerto ``ComprobadorDependencia``."""

    def __init__(self, nombre: str = "bd", *, sano: bool = True, falla: bool = False) -> None:
        self.nombre = nombre
        self._sano = sano
        self._falla = falla

    async def comprobar(self) -> bool:
        if self._falla:
            raise ConnectionError("dependencia caída")
        return self._sano


@pytest.fixture(autouse=True)
def configuracion_limpia() -> Iterator[None]:
    """Cada prueba lee la configuración desde cero (permite usar ``monkeypatch.setenv``)."""
    obtener_configuracion.cache_clear()
    yield
    obtener_configuracion.cache_clear()


@pytest.fixture
def app() -> FastAPI:
    aplicacion = crear_aplicacion()
    aplicacion.dependency_overrides[obtener_comprobadores] = lambda: [ComprobadorFalso("bd")]
    return aplicacion


@pytest.fixture
async def cliente(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    transporte = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transporte, base_url="http://prueba") as cliente:
        yield cliente
