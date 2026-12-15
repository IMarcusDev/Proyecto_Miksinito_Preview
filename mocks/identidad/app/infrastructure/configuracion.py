"""Configuración del servicio leída de variables de entorno (patrón Singleton)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Variables de entorno del servicio. Los secretos nunca se versionan (ver .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    nombre_servicio: str = "mock-identidad"
    version: str = "0.0.1"
    entorno: Literal["desarrollo", "pruebas", "produccion"] = "desarrollo"
    nivel_log: str = "INFO"

    timeout_http_segundos: float = 5.0

    jwt_clave_publica: str = ""
    jwt_clave_publica_archivo: Path | None = None
    jwt_algoritmo: str = "RS256"
    jwt_emisor: str = "ms-usuarios"

    token_servicio: str = ""

    # Demora de la cédula "sin respuesta" (mayor que el timeout de 10 s de ms-usuarios).
    retardo_sin_respuesta_segundos: float = 15.0

    def clave_publica_jwt(self) -> str:
        """Devuelve la clave pública PEM desde el archivo (secreto montado) o la variable."""
        if self.jwt_clave_publica_archivo and self.jwt_clave_publica_archivo.is_file():
            return self.jwt_clave_publica_archivo.read_text(encoding="utf-8")
        return self.jwt_clave_publica.replace("\\n", "\n")


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Única instancia de la configuración por proceso."""
    return Configuracion()
