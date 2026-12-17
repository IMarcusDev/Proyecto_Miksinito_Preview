"""Adaptadores HTTP del gateway: reenvío de solicitudes y consulta de salud.

El cliente del proxy es distinto del cliente entre servicios: **nunca** adjunta el token
interno de servicio, y además se elimina cualquier ``X-Token-Servicio`` que envíe el
navegador, para que una solicitud de la SPA no pueda hacerse pasar por un microservicio.
"""

import time
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

import httpx

from app.application.salud_agregada import SaludServicio
from app.domain.errores import ErrorServicioExterno
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import CABECERA_TOKEN_SERVICIO
from app.infrastructure.observabilidad import CABECERA_ID_SOLICITUD

CABECERAS_EXCLUIDAS = frozenset(
    {
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailer",
        "transfer-encoding",
        "upgrade",
        "host",
        "content-length",
        "content-encoding",
        CABECERA_TOKEN_SERVICIO.lower(),
    }
)


# El gateway fija estas cabeceras; las que envíe el cliente se descartan (no son confiables).
CABECERAS_CONTROLADAS = frozenset(
    {CABECERA_ID_SOLICITUD.lower(), "x-forwarded-for", "x-forwarded-proto"}
)


def filtrar_cabeceras(
    cabeceras: httpx.Headers | dict[str, str], excluidas: frozenset[str] = CABECERAS_EXCLUIDAS
) -> dict[str, str]:
    return {k: v for k, v in cabeceras.items() if k.lower() not in excluidas}


@dataclass(frozen=True)
class RespuestaReenviada:
    estado_http: int
    contenido: bytes
    cabeceras: dict[str, str]


class ReenviadorHttp:
    """Reenvía la solicitud al microservicio destino y devuelve su respuesta."""

    def __init__(self, cliente: httpx.AsyncClient) -> None:
        self._cliente = cliente

    async def reenviar(
        self,
        metodo: str,
        url: str,
        *,
        consulta: str,
        cabeceras: dict[str, str],
        cuerpo: bytes,
        ip_cliente: str,
        id_solicitud: str | None,
        servicio: str,
    ) -> RespuestaReenviada:
        salientes = filtrar_cabeceras(cabeceras, CABECERAS_EXCLUIDAS | CABECERAS_CONTROLADAS)
        salientes["X-Forwarded-For"] = ip_cliente
        salientes["X-Forwarded-Proto"] = "https"
        if id_solicitud:
            salientes[CABECERA_ID_SOLICITUD] = id_solicitud
        destino = f"{url}?{consulta}" if consulta else url
        try:
            respuesta = await self._cliente.request(
                metodo, destino, headers=salientes, content=cuerpo
            )
        except httpx.TimeoutException as error:
            raise ErrorServicioExterno(
                f"El servicio {servicio} no respondió a tiempo.", codigo="TIEMPO_AGOTADO"
            ) from error
        except httpx.TransportError as error:
            raise ErrorServicioExterno(f"El servicio {servicio} no está disponible.") from error
        return RespuestaReenviada(
            respuesta.status_code, respuesta.content, filtrar_cabeceras(respuesta.headers)
        )


class ConsultorSaludHttp:
    """Adaptador del puerto ``ConsultorSaludServicio``."""

    def __init__(self, cliente: httpx.AsyncClient, timeout_segundos: float) -> None:
        self._cliente = cliente
        self._timeout = timeout_segundos

    async def consultar(self, url_base: str) -> SaludServicio:
        inicio = time.perf_counter()
        try:
            respuesta = await self._cliente.get(
                f"{url_base.rstrip('/')}/salud", timeout=self._timeout
            )
            datos = respuesta.json()
        except (httpx.HTTPError, ValueError):
            return SaludServicio(estado="caido")
        latencia = round((time.perf_counter() - inicio) * 1000, 1)
        estado: Literal["ok", "degradado"] = (
            "ok" if respuesta.status_code == 200 and datos.get("estado") == "ok" else "degradado"
        )
        return SaludServicio(
            estado=estado,
            version=datos.get("version"),
            dependencias=dict(datos.get("dependencias", {})),
            latencia_ms=latencia,
        )


@lru_cache
def obtener_cliente_proxy() -> httpx.AsyncClient:
    """Cliente del proxy (singleton), sin el token interno de servicio."""
    configuracion = obtener_configuracion()
    return httpx.AsyncClient(
        timeout=httpx.Timeout(configuracion.timeout_proxy_segundos),
        limits=httpx.Limits(max_connections=200, max_keepalive_connections=50, keepalive_expiry=4),
        follow_redirects=False,
    )


async def cerrar_cliente_proxy() -> None:
    if obtener_cliente_proxy.cache_info().currsize:
        await obtener_cliente_proxy().aclose()
        obtener_cliente_proxy.cache_clear()
