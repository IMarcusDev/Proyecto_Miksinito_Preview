"""Configuración del servicio leída de variables de entorno (patrón Singleton)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Variables de entorno del servicio. Los secretos nunca se versionan (ver .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    nombre_servicio: str = "ms-usuarios"
    version: str = "0.0.1"
    entorno: Literal["desarrollo", "pruebas", "produccion"] = "desarrollo"
    nivel_log: str = "INFO"

    url_bd: str = "postgresql+asyncpg://app_usuarios@localhost:5433/bd_usuarios"
    url_bd_migracion: str | None = None
    tamano_pool: int = 10
    max_desborde_pool: int = 5

    timeout_http_segundos: float = 5.0

    jwt_clave_publica: str = ""
    jwt_clave_publica_archivo: Path | None = None
    jwt_algoritmo: str = "RS256"
    jwt_emisor: str = "ms-usuarios"

    token_servicio: str = ""

    # Emisión de JWT (solo ms-usuarios tiene la clave privada).
    jwt_clave_privada: str = ""
    jwt_clave_privada_archivo: Path | None = None
    jwt_minutos_sesion: int = 30

    # RNF-04: cifrado en reposo (Fernet) y HMAC para cédula y códigos (ADR-006).
    clave_cifrado_datos: str = ""
    clave_hmac: str = ""

    url_mock_identidad: str = "http://localhost:8009"
    timeout_identidad_segundos: float = 10.0
    intervalo_reintento_verificacion_segundos: float = 60.0

    url_ms_auditoria: str = "http://localhost:8006"

    smtp_host: str = "localhost"
    smtp_puerto: int = 1025
    correo_remitente: str = "no-responder@casino-virtual.local"
    totp_emisor: str = "Casino Virtual"

    def clave_privada_jwt(self) -> str:
        if self.jwt_clave_privada_archivo and self.jwt_clave_privada_archivo.is_file():
            return self.jwt_clave_privada_archivo.read_text(encoding="utf-8")
        return self.jwt_clave_privada.replace("\\n", "\n")

    def clave_publica_jwt(self) -> str:
        """Devuelve la clave pública PEM desde el archivo (secreto montado) o la variable."""
        if self.jwt_clave_publica_archivo and self.jwt_clave_publica_archivo.is_file():
            return self.jwt_clave_publica_archivo.read_text(encoding="utf-8")
        return self.jwt_clave_publica.replace("\\n", "\n")


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Única instancia de la configuración por proceso."""
    return Configuracion()
