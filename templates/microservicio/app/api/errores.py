"""Formato común de error: ``{"codigo": ..., "mensaje": ..., "regla": ...}``."""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from app.domain.errores import (
    ErrorConflicto,
    ErrorDominio,
    ErrorNoAutenticado,
    ErrorNoEncontrado,
    ErrorPermiso,
    ErrorReglaNegocio,
    ErrorServicioExterno,
    ErrorValidacion,
)

_registro = logging.getLogger(__name__)

ESTADOS_HTTP: dict[type[ErrorDominio], int] = {
    ErrorValidacion: 422,
    ErrorReglaNegocio: 422,
    ErrorConflicto: 409,
    ErrorNoEncontrado: 404,
    ErrorNoAutenticado: 401,
    ErrorPermiso: 403,
    ErrorServicioExterno: 503,
}

_CODIGOS_HTTP: dict[int, str] = {
    404: "RUTA_NO_ENCONTRADA",
    405: "METODO_NO_PERMITIDO",
    429: "DEMASIADAS_SOLICITUDES",
}


class RespuestaError(BaseModel):
    """Esquema del cuerpo de error (ver contracts/comun/error.schema.json)."""

    codigo: str
    mensaje: str
    regla: str | None = None
    detalles: list[dict[str, Any]] | None = None


def respuesta_error(
    estado_http: int,
    codigo: str,
    mensaje: str,
    regla: str | None = None,
    detalles: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    cuerpo = RespuestaError(codigo=codigo, mensaje=mensaje, regla=regla, detalles=detalles)
    return JSONResponse(status_code=estado_http, content=cuerpo.model_dump(exclude_none=True))


def estado_http_de(error: ErrorDominio) -> int:
    for clase in type(error).__mro__:
        if clase in ESTADOS_HTTP:
            return ESTADOS_HTTP[clase]
    return 400


async def _manejar_error_dominio(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, ErrorDominio)  # noqa: S101 - el registro garantiza el tipo
    return respuesta_error(estado_http_de(error), error.codigo, error.mensaje, error.regla)


async def _manejar_http(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, HTTPException)  # noqa: S101
    codigo = _CODIGOS_HTTP.get(error.status_code, f"ERROR_HTTP_{error.status_code}")
    return respuesta_error(error.status_code, codigo, str(error.detail))


async def _manejar_validacion(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, RequestValidationError)  # noqa: S101
    detalles = [
        {"campo": ".".join(str(parte) for parte in item["loc"]), "mensaje": item["msg"]}
        for item in error.errors()
    ]
    return respuesta_error(
        422, "SOLICITUD_INVALIDA", "La solicitud tiene datos inválidos.", detalles=detalles
    )


async def _manejar_inesperado(_: Request, error: Exception) -> JSONResponse:
    _registro.exception("error no controlado", exc_info=error)
    return respuesta_error(500, "ERROR_INTERNO", "Ocurrió un error inesperado. Intenta de nuevo.")


def registrar_manejadores_error(app: FastAPI) -> None:
    app.add_exception_handler(ErrorDominio, _manejar_error_dominio)
    app.add_exception_handler(HTTPException, _manejar_http)
    app.add_exception_handler(RequestValidationError, _manejar_validacion)
    app.add_exception_handler(Exception, _manejar_inesperado)
