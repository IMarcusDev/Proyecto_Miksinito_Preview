"""Tabla de enrutamiento del API Gateway (ADR-002).

``/api/<prefijo>/<resto>`` se reenvía a ``<url del servicio>/<prefijo>/<resto>``: cada
microservicio publica sus endpoints bajo su propio prefijo. Las rutas son privadas por
defecto; solo las declaradas en ``RUTAS_PUBLICAS`` se atienden sin JWT.
"""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Final

from app.domain.errores import ErrorNoEncontrado


@dataclass(frozen=True)
class Ruta:
    """Prefijo público de la API y servicio que lo atiende."""

    prefijo: str
    servicio: str


@dataclass(frozen=True)
class RutaPublica:
    """Ruta que no exige sesión (Apéndice E: visitante)."""

    metodo: str
    patron: str

    def coincide(self, metodo: str, ruta: str) -> bool:
        return self.metodo == metodo.upper() and re.fullmatch(self.patron, ruta) is not None


@dataclass(frozen=True)
class Destino:
    servicio: str
    url: str


TABLA_RUTAS: Final[tuple[Ruta, ...]] = (
    Ruta("usuarios", "ms-usuarios"),
    Ruta("billetera", "ms-usuarios"),
    Ruta("juegos", "ms-orquestador"),
    Ruta("auditoria", "ms-auditoria"),
    Ruta("estadisticas", "ms-estadisticas"),
)

# Únicas operaciones del visitante (Apéndice E): registro, activación, inicio de sesión
# y consulta de la tabla de pagos. Todo lo demás exige un JWT válido.
RUTAS_PUBLICAS: Final[tuple[RutaPublica, ...]] = (
    RutaPublica("POST", r"/api/usuarios/registro"),
    RutaPublica("POST", r"/api/usuarios/activacion"),
    RutaPublica("POST", r"/api/usuarios/activacion/reenvio"),
    RutaPublica("POST", r"/api/usuarios/sesion"),
    RutaPublica("GET", r"/api/juegos/tabla-pagos(/[a-z-]+)?"),
)


class Enrutador:
    """Resuelve el servicio destino de cada solicitud y si la ruta es pública."""

    def __init__(
        self,
        urls_servicios: Mapping[str, str],
        rutas: Iterable[Ruta] = TABLA_RUTAS,
        publicas: Iterable[RutaPublica] = RUTAS_PUBLICAS,
    ) -> None:
        self._servicio_por_prefijo = {ruta.prefijo: ruta.servicio for ruta in rutas}
        self._urls = dict(urls_servicios)
        self._publicas = tuple(publicas)

    def resolver(self, prefijo: str, resto: str) -> Destino:
        servicio = self._servicio_por_prefijo.get(prefijo)
        if servicio is None or servicio not in self._urls:
            raise ErrorNoEncontrado(
                f"No existe la ruta /api/{prefijo}.", codigo="RUTA_NO_ENCONTRADA"
            )
        base = self._urls[servicio].rstrip("/")
        sufijo = f"/{resto}" if resto else ""
        return Destino(servicio=servicio, url=f"{base}/{prefijo}{sufijo}")

    def es_publica(self, metodo: str, ruta: str) -> bool:
        return any(publica.coincide(metodo, ruta) for publica in self._publicas)
