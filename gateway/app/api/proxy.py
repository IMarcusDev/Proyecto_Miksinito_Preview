"""Rutas del gateway: salud agregada y reenvío de ``/api/<prefijo>/...`` a cada servicio."""

from typing import Annotated, Any
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.api.dependencias import obtener_validador
from app.api.errores import respuesta_error
from app.application.enrutamiento import Enrutador
from app.application.salud_agregada import ConsultarSaludAgregada
from app.application.seguridad import UsuarioAutenticado, ValidadorToken
from app.domain.errores import ErrorNoAutenticado, ErrorServicioExterno
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import obtener_cliente_http
from app.infrastructure.limite_tasa import LimitadorTasa, obtener_limitador
from app.infrastructure.observabilidad import id_solicitud_actual
from app.infrastructure.proxy import (
    ConsultorSaludHttp,
    ReenviadorHttp,
    obtener_cliente_proxy,
)

router = APIRouter(prefix="/api")

METODOS = ["GET", "POST", "PUT", "PATCH", "DELETE"]


async def obtener_enrutador() -> Enrutador:
    return Enrutador(obtener_configuracion().urls_servicios())


async def obtener_reenviador() -> ReenviadorHttp:
    return ReenviadorHttp(obtener_cliente_proxy())


def obtener_caso_salud_agregada() -> ConsultarSaludAgregada:
    configuracion = obtener_configuracion()
    consultor = ConsultorSaludHttp(obtener_cliente_proxy(), configuracion.timeout_salud_segundos)
    return ConsultarSaludAgregada(
        configuracion.version, configuracion.urls_monitoreadas(), consultor
    )


class SaludServicioRespuesta(BaseModel):
    estado: str
    version: str | None
    dependencias: dict[str, str]
    latencia_ms: float | None


class SaludAgregadaRespuesta(BaseModel):
    estado: str
    version_gateway: str
    servicios: dict[str, SaludServicioRespuesta]


@router.get("/salud", response_model=SaludAgregadaRespuesta, tags=["operación"])
async def salud_agregada(
    caso: Annotated[ConsultarSaludAgregada, Depends(obtener_caso_salud_agregada)],
    respuesta: Response,
) -> SaludAgregadaRespuesta:
    """Estado de todos los servicios. 200 si todos están sanos; 503 si alguno falla."""
    salud = await caso.ejecutar()
    if salud.estado != "ok":
        respuesta.status_code = 503
    return SaludAgregadaRespuesta(
        estado=salud.estado,
        version_gateway=salud.version_gateway,
        servicios={
            nombre: SaludServicioRespuesta(**vars(servicio))
            for nombre, servicio in salud.servicios.items()
        },
    )


def _ip_cliente(solicitud: Request) -> str:
    return solicitud.client.host if solicitud.client else "desconocida"


def _token_bearer(solicitud: Request) -> str | None:
    autorizacion = solicitud.headers.get("authorization", "")
    esquema, _, token = autorizacion.partition(" ")
    return token if esquema.lower() == "bearer" and token else None


async def _comprobar_sesion(usuario: UsuarioAutenticado) -> None:
    if usuario.rol != "jugador" or usuario.emitido is None:
        return
    try:
        id_usuario = UUID(usuario.id_usuario)
    except ValueError as error:
        raise ErrorNoAutenticado(
            "El token no identifica a un jugador.", codigo="TOKEN_INVALIDO"
        ) from error
    url = obtener_configuracion().url_ms_usuarios.rstrip("/")
    try:
        respuesta = await obtener_cliente_http().get(
            f"{url}/interno/sesiones/{id_usuario}", params={"emitido": usuario.emitido}
        )
    except httpx.HTTPError as error:
        raise ErrorServicioExterno("No se pudo verificar la vigencia de la sesión.") from error
    if respuesta.status_code == 401:
        raise ErrorNoAutenticado("Vuelve a iniciar sesión.", codigo="SESION_REVOCADA")
    if respuesta.status_code != 204:
        raise ErrorServicioExterno("No se pudo verificar la vigencia de la sesión.")


@router.api_route("/{prefijo}/{resto:path}", methods=METODOS, include_in_schema=False)
@router.api_route("/{prefijo}", methods=METODOS, include_in_schema=False)
async def reenviar(
    solicitud: Request,
    prefijo: str,
    enrutador: Annotated[Enrutador, Depends(obtener_enrutador)],
    reenviador: Annotated[ReenviadorHttp, Depends(obtener_reenviador)],
    validador: Annotated[ValidadorToken, Depends(obtener_validador)],
    limitador: Annotated[LimitadorTasa, Depends(obtener_limitador)],
    resto: str = "",
) -> Any:
    ip = _ip_cliente(solicitud)
    if not limitador.permitir(ip):
        return _demasiadas_solicitudes(limitador.segundos_para_reintentar(ip))

    destino = enrutador.resolver(prefijo, resto)
    if not enrutador.es_publica(solicitud.method, solicitud.url.path):
        token = _token_bearer(solicitud)
        if token is None:
            raise ErrorNoAutenticado("Debes iniciar sesión para continuar.")
        await _comprobar_sesion(validador.validar(token))

    reenviada = await reenviador.reenviar(
        solicitud.method,
        destino.url,
        consulta=solicitud.url.query,
        cabeceras=dict(solicitud.headers),
        cuerpo=await solicitud.body(),
        ip_cliente=ip,
        id_solicitud=id_solicitud_actual.get(),
        servicio=destino.servicio,
    )
    return Response(
        content=reenviada.contenido,
        status_code=reenviada.estado_http,
        headers=reenviada.cabeceras,
    )


def _demasiadas_solicitudes(segundos: int) -> JSONResponse:
    respuesta = respuesta_error(
        429, "DEMASIADAS_SOLICITUDES", "Demasiadas solicitudes. Espera un momento."
    )
    respuesta.headers["Retry-After"] = str(segundos)
    return respuesta
