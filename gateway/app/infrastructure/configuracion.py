"""Configuración del servicio leída de variables de entorno (patrón Singleton)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Variables de entorno del servicio. Los secretos nunca se versionan (ver .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    nombre_servicio: str = "gateway"
    version: str = "0.0.1"
    entorno: Literal["desarrollo", "pruebas", "produccion"] = "desarrollo"
    nivel_log: str = "INFO"

    timeout_http_segundos: float = 5.0

    jwt_clave_publica: str = ""
    jwt_clave_publica_archivo: Path | None = None
    jwt_algoritmo: str = "RS256"
    jwt_emisor: str = "ms-usuarios"

    token_servicio: str = ""

    # Enrutamiento: microservicios que exponen la API a la SPA.
    url_ms_usuarios: str = "http://localhost:8001"
    url_ms_orquestador: str = "http://localhost:8002"
    url_ms_auditoria: str = "http://localhost:8006"
    url_ms_estadisticas: str = "http://localhost:8007"

    # Monitoreo: servicios internos cuya salud se publica en /api/salud (no se enrutan).
    url_ms_tragamonedas: str = "http://localhost:8003"
    url_ms_ruleta: str = "http://localhost:8004"
    url_ms_blackjack: str = "http://localhost:8005"
    url_mock_identidad: str = "http://localhost:8009"

    cors_origenes: str = "https://localhost,http://localhost:5173"
    limite_tasa_por_minuto: int = 300
    timeout_salud_segundos: float = 2.0
    # Debe superar el timeout más largo de un servicio interno (identidad: 10 s, RF-02).
    timeout_proxy_segundos: float = 15.0

    def urls_servicios(self) -> dict[str, str]:
        """Servicios a los que el gateway enruta solicitudes de la SPA."""
        return {
            "ms-usuarios": self.url_ms_usuarios,
            "ms-orquestador": self.url_ms_orquestador,
            "ms-auditoria": self.url_ms_auditoria,
            "ms-estadisticas": self.url_ms_estadisticas,
        }

    def urls_monitoreadas(self) -> dict[str, str]:
        """Todos los servicios cuya salud se agrega en /api/salud."""
        return self.urls_servicios() | {
            "ms-tragamonedas": self.url_ms_tragamonedas,
            "ms-ruleta": self.url_ms_ruleta,
            "ms-blackjack": self.url_ms_blackjack,
            "mock-identidad": self.url_mock_identidad,
        }

    def lista_cors(self) -> list[str]:
        return [origen.strip() for origen in self.cors_origenes.split(",") if origen.strip()]

    def clave_publica_jwt(self) -> str:
        """Devuelve la clave pública PEM desde el archivo (secreto montado) o la variable."""
        if self.jwt_clave_publica_archivo and self.jwt_clave_publica_archivo.is_file():
            return self.jwt_clave_publica_archivo.read_text(encoding="utf-8")
        return self.jwt_clave_publica.replace("\\n", "\n")


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Única instancia de la configuración por proceso."""
    return Configuracion()
