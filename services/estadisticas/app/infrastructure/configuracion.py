"""Configuración del servicio leída de variables de entorno (patrón Singleton)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Variables de entorno del servicio. Los secretos nunca se versionan (ver .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    nombre_servicio: str = "ms-estadisticas"
    version: str = "0.0.1"
    entorno: Literal["desarrollo", "pruebas", "produccion"] = "desarrollo"
    nivel_log: str = "INFO"

    url_bd: str = "postgresql+asyncpg://app_estadisticas@localhost:5435/bd_auditoria"
    url_bd_migracion: str | None = None
    tamano_pool: int = 10
    max_desborde_pool: int = 5

    timeout_http_segundos: float = 5.0
    url_ms_usuarios: str = "http://localhost:8001"
    url_ms_orquestador: str = "http://localhost:8002"

    jwt_clave_publica: str = ""
    jwt_clave_publica_archivo: Path | None = None
    jwt_algoritmo: str = "RS256"
    jwt_emisor: str = "ms-usuarios"

    token_servicio: str = ""

    def clave_publica_jwt(self) -> str:
        """Devuelve la clave pública PEM desde el archivo (secreto montado) o la variable."""
        if self.jwt_clave_publica_archivo and self.jwt_clave_publica_archivo.is_file():
            return self.jwt_clave_publica_archivo.read_text(encoding="utf-8")
        return self.jwt_clave_publica.replace("\\n", "\n")


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Única instancia de la configuración por proceso."""
    return Configuracion()
