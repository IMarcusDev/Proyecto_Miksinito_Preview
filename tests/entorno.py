"""Utilidades de las pruebas transversales: lectura de .env y datos del stack levantado."""

import os
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent

requiere_stack = pytest.mark.skipif(
    os.getenv("PRUEBAS_INTEGRACION") != "1",
    reason="requiere el stack levantado y PRUEBAS_INTEGRACION=1",
)


@cache
def variables() -> dict[str, str]:
    """Variables de .env (o del entorno del pipeline, que tienen prioridad)."""
    valores: dict[str, str] = {}
    archivo = RAIZ / ".env"
    if archivo.exists():
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if linea.strip() and not linea.lstrip().startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                valores[clave.strip()] = valor.strip()
    return valores | dict(os.environ)


def url_gateway() -> str:
    return variables().get("URL_GATEWAY", "http://localhost:8000")


@dataclass(frozen=True)
class BaseDeDatos:
    nombre: str
    puerto: int


BASES = (
    BaseDeDatos("bd_usuarios", 5433),
    BaseDeDatos("bd_juegos", 5434),
    BaseDeDatos("bd_auditoria", 5435),
)


@dataclass(frozen=True)
class Credencial:
    rol: str
    variable_clave: str
    base_propia: str

    @property
    def clave(self) -> str:
        return variables()[self.variable_clave]


CREDENCIALES = (
    Credencial("app_usuarios", "CLAVE_APP_USUARIOS", "bd_usuarios"),
    Credencial("migrador_usuarios", "CLAVE_MIGRADOR_USUARIOS", "bd_usuarios"),
    Credencial("app_orquestador", "CLAVE_APP_ORQUESTADOR", "bd_juegos"),
    Credencial("migrador_orquestador", "CLAVE_MIGRADOR_ORQUESTADOR", "bd_juegos"),
    Credencial("app_auditoria", "CLAVE_APP_AUDITORIA", "bd_auditoria"),
    Credencial("migrador_auditoria", "CLAVE_MIGRADOR_AUDITORIA", "bd_auditoria"),
    Credencial("app_estadisticas", "CLAVE_APP_ESTADISTICAS", "bd_auditoria"),
    Credencial("migrador_estadisticas", "CLAVE_MIGRADOR_ESTADISTICAS", "bd_auditoria"),
)
