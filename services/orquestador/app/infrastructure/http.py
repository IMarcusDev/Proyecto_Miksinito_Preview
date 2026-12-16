"""Cliente HTTP único por proceso (patrón Singleton) para llamar a otros servicios.

Propaga el ``X-Request-ID`` en curso y el token interno de servicio en cada petición.
Los timeouts son explícitos; los reintentos y el circuit breaker se agregan por cliente
concreto en las iteraciones que los necesitan.
"""

from functools import lru_cache

import httpx

from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.observabilidad import CABECERA_ID_SOLICITUD, id_solicitud_actual

CABECERA_TOKEN_SERVICIO = "X-Token-Servicio"  # noqa: S105 - nombre de cabecera, no un secreto


async def _propagar_contexto(peticion: httpx.Request) -> None:
    id_solicitud = id_solicitud_actual.get()
    if id_solicitud:
        peticion.headers[CABECERA_ID_SOLICITUD] = id_solicitud
    token = obtener_configuracion().token_servicio
    if token:
        peticion.headers[CABECERA_TOKEN_SERVICIO] = token


@lru_cache
def obtener_cliente_http() -> httpx.AsyncClient:
    """Cliente compartido: reutiliza conexiones (keep-alive) entre solicitudes."""
    configuracion = obtener_configuracion()
    return httpx.AsyncClient(
        timeout=httpx.Timeout(configuracion.timeout_http_segundos),
        limits=httpx.Limits(max_keepalive_connections=64, keepalive_expiry=4),
        event_hooks={"request": [_propagar_contexto]},
    )


async def cerrar_cliente_http() -> None:
    """Cierra el cliente al apagar el servicio."""
    if obtener_cliente_http.cache_info().currsize:
        await obtener_cliente_http().aclose()
        obtener_cliente_http.cache_clear()
