"""Observabilidad: identificador de solicitud, logs JSON estructurados y registro de accesos."""

import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

CABECERA_ID_SOLICITUD = "X-Request-ID"
_PATRON_ID_VALIDO = re.compile(r"^[A-Za-z0-9._-]{8,64}$")

id_solicitud_actual: ContextVar[str | None] = ContextVar("id_solicitud", default=None)

_registro_accesos = logging.getLogger("acceso")


def normalizar_id_solicitud(valor: str | None) -> str:
    """Acepta el identificador recibido si es seguro; si no, genera uno nuevo."""
    if valor and _PATRON_ID_VALIDO.fullmatch(valor):
        return valor
    return uuid.uuid4().hex


class FormateadorJSON(logging.Formatter):
    """Una línea JSON por evento, con el servicio y el ``X-Request-ID`` en curso."""

    def __init__(self, servicio: str) -> None:
        super().__init__()
        self._servicio = servicio

    def format(self, record: logging.LogRecord) -> str:
        datos: dict[str, Any] = {
            "fecha": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "nivel": record.levelname,
            "servicio": self._servicio,
            "origen": record.name,
            "mensaje": record.getMessage(),
            "id_solicitud": id_solicitud_actual.get(),
        }
        extras = getattr(record, "datos", None)
        if isinstance(extras, dict):
            datos.update(extras)
        if record.exc_info:
            datos["excepcion"] = self.formatException(record.exc_info)
        return json.dumps(datos, ensure_ascii=False, default=str)


def configurar_logs(servicio: str, nivel: str = "INFO") -> None:
    """Redirige todos los logs (incluidos los de uvicorn) a stdout en formato JSON."""
    manejador = logging.StreamHandler(sys.stdout)
    manejador.setFormatter(FormateadorJSON(servicio))
    raiz = logging.getLogger()
    raiz.handlers = [manejador]
    raiz.setLevel(nivel.upper())
    for nombre in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        registro = logging.getLogger(nombre)
        registro.handlers = []
        registro.propagate = True


class MiddlewareObservabilidad:
    """Middleware ASGI: asigna el ``X-Request-ID``, lo devuelve y registra cada acceso."""

    def __init__(self, app: ASGIApp, rutas_silenciosas: frozenset[str] = frozenset()) -> None:
        self._app = app
        self._rutas_silenciosas = rutas_silenciosas

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        id_solicitud = normalizar_id_solicitud(Headers(scope=scope).get(CABECERA_ID_SOLICITUD))
        token = id_solicitud_actual.set(id_solicitud)
        inicio = time.perf_counter()
        estado_http = 500

        async def enviar(mensaje: Message) -> None:
            nonlocal estado_http
            if mensaje["type"] == "http.response.start":
                estado_http = int(mensaje["status"])
                MutableHeaders(scope=mensaje)[CABECERA_ID_SOLICITUD] = id_solicitud
            await send(mensaje)

        try:
            await self._app(scope, receive, enviar)
        finally:
            ruta = str(scope.get("path", ""))
            if ruta not in self._rutas_silenciosas:
                _registro_accesos.info(
                    "solicitud atendida",
                    extra={
                        "datos": {
                            "metodo": scope.get("method"),
                            "ruta": ruta,
                            "estado_http": estado_http,
                            "duracion_ms": round((time.perf_counter() - inicio) * 1000, 2),
                        }
                    },
                )
            id_solicitud_actual.reset(token)
