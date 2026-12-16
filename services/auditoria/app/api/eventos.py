"""Endpoints de IAuditoria: registrarEvento (interno), consultarBitacora y verificarCadena."""

import ipaddress
from datetime import datetime
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response
from pydantic import BaseModel, Field, StringConstraints, field_validator

from app.api.dependencias import obtener_validador, requiere_servicio_interno, usuario_actual
from app.application.bitacora import (
    TAMANO_MAXIMO_PAGINA,
    ConsultarBitacora,
    FiltroEventos,
    NuevoEvento,
    RegistrarEvento,
    VerificarCadena,
)
from app.application.reportes import exportar_csv, exportar_pdf
from app.application.seguridad import UsuarioAutenticado, ValidadorToken
from app.domain.bitacora import EventoAuditoria
from app.domain.errores import ErrorNoAutenticado, ErrorNoEncontrado, ErrorPermiso
from app.infrastructure.bd import obtener_fabrica_sesiones
from app.infrastructure.http import CABECERA_TOKEN_SERVICIO
from app.infrastructure.repositorio import RepositorioBitacoraSql

router = APIRouter(prefix="/auditoria", tags=["auditoría"])


# ------------------------------------------------------------------ composición
async def obtener_repositorio() -> RepositorioBitacoraSql:
    return RepositorioBitacoraSql(obtener_fabrica_sesiones())


Repositorio = Annotated[RepositorioBitacoraSql, Depends(obtener_repositorio)]


async def obtener_registrar(repositorio: Repositorio) -> RegistrarEvento:
    return RegistrarEvento(repositorio)


Registrar = Annotated[RegistrarEvento, Depends(obtener_registrar)]


def ip_de(solicitud: Request) -> str:
    """IP del cliente (uvicorn ya aplica el X-Forwarded-For que fija el gateway)."""
    # Valor de auditoría cuando la solicitud no tiene dirección de cliente.
    return solicitud.client.host if solicitud.client else "0.0.0.0"  # noqa: S104  # nosec B104


async def requiere_auditor(
    usuario: Annotated[UsuarioAutenticado, Depends(usuario_actual)],
    registrar: Registrar,
    solicitud: Request,
) -> UsuarioAutenticado:
    """Solo el auditor de cumplimiento consulta la auditoría; todo intento ajeno se audita."""
    if usuario.rol != "auditor_cumplimiento":
        await registrar.ejecutar(
            NuevoEvento(
                tipo_evento="intento_no_autorizado",
                descripcion_evento=f"Intento de acceso a la auditoría con rol {usuario.rol}",
                ip_origen=ip_de(solicitud),
                id_usuario=UUID(usuario.id_usuario),
                datos_nuevos={"ruta": solicitud.url.path, "metodo": solicitud.method},
            )
        )
        raise ErrorPermiso(
            "Solo el auditor de cumplimiento puede consultar la auditoría.", regla="RN-21"
        )
    return usuario


Auditor = Annotated[UsuarioAutenticado, Depends(requiere_auditor)]


# ------------------------------------------------------------------ esquemas
class RegistroEvento(BaseModel):
    """Contrato: contracts/auditoria/registrar_evento.schema.json."""

    tipo_evento: str = Field(min_length=1, max_length=50)
    descripcion_evento: str = Field(min_length=1, max_length=500)
    ip_origen: str = Field(max_length=45)
    id_usuario: UUID | None = None
    datos_anteriores: dict[str, Any] | None = None
    datos_nuevos: dict[str, Any] | None = None

    @field_validator("ip_origen")
    @classmethod
    def validar_ip(cls, valor: str) -> str:
        ipaddress.ip_address(valor)
        return valor


class EventoRespuesta(BaseModel):
    id_evento: UUID
    tipo_evento: str
    id_usuario: UUID | None
    fecha_evento: datetime
    descripcion_evento: str
    datos_anteriores: str | None
    datos_nuevos: str | None
    ip_origen: str
    hash_anterior: str
    hash_evento: str

    @classmethod
    def de(cls, evento: EventoAuditoria) -> "EventoRespuesta":
        return cls(**vars(evento))


class PaginaRespuesta(BaseModel):
    total: int
    pagina: int
    tamano: int
    eventos: list[EventoRespuesta]


class VerificacionRespuesta(BaseModel):
    integra: bool
    total_eventos: int
    id_primer_evento_alterado: UUID | None


class ObservacionEntrada(BaseModel):
    texto: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


async def _auditar_escritura(
    usuario: UsuarioAutenticado, registrar: Registrar, solicitud: Request
) -> None:
    await registrar.ejecutar(
        NuevoEvento(
            "intento_no_autorizado",
            "Intento de modificar la bitácora",
            ip_de(solicitud),
            UUID(usuario.id_usuario),
            datos_nuevos={"ruta": solicitud.url.path, "metodo": solicitud.method},
        )
    )


async def _solo_servicio(
    registrar: Registrar,
    solicitud: Request,
    validador: Annotated[ValidadorToken, Depends(obtener_validador)],
    token: Annotated[str | None, Header(alias=CABECERA_TOKEN_SERVICIO)] = None,
) -> None:
    try:
        await requiere_servicio_interno(token)
    except ErrorPermiso:
        esquema, _, credencial = solicitud.headers.get("authorization", "").partition(" ")
        if esquema.lower() == "bearer":
            try:
                usuario = validador.validar(credencial)
            except ErrorNoAutenticado:
                pass
            else:
                await _auditar_escritura(usuario, registrar, solicitud)
        raise


# ------------------------------------------------------------------ rutas
@router.post(
    "/eventos",
    status_code=201,
    response_model=EventoRespuesta,
    dependencies=[Depends(_solo_servicio)],
    summary="registrarEvento (solo servicios internos)",
)
async def registrar_evento(cuerpo: RegistroEvento, registrar: Registrar) -> EventoRespuesta:
    evento = await registrar.ejecutar(NuevoEvento(**cuerpo.model_dump()))
    return EventoRespuesta.de(evento)


@router.post("/eventos/lote", status_code=204, dependencies=[Depends(_solo_servicio)])
async def registrar_lote(
    eventos: Annotated[list[RegistroEvento], Field(min_length=1, max_length=8)],
    registrar: Registrar,
) -> None:
    await registrar.ejecutar_lote([NuevoEvento(**evento.model_dump()) for evento in eventos])


@router.get("/eventos", response_model=PaginaRespuesta, summary="consultarBitacora (auditor)")
async def consultar_bitacora(
    auditor: Auditor,
    repositorio: Repositorio,
    registrar: Registrar,
    solicitud: Request,
    id_usuario: UUID | None = None,
    tipo_evento: Annotated[str | None, Query(max_length=50)] = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamano: Annotated[int, Query(ge=1, le=TAMANO_MAXIMO_PAGINA)] = 50,
) -> PaginaRespuesta:
    filtro = FiltroEventos(id_usuario, tipo_evento, desde, hasta)
    resultado = await ConsultarBitacora(repositorio, registrar).ejecutar(
        auditor, filtro, pagina, tamano, ip_de(solicitud)
    )
    return PaginaRespuesta(
        total=resultado.total,
        pagina=pagina,
        tamano=tamano,
        eventos=[EventoRespuesta.de(e) for e in resultado.eventos],
    )


@router.get(
    "/verificacion", response_model=VerificacionRespuesta, summary="verificarCadena (auditor)"
)
async def verificar_cadena(
    auditor: Auditor, repositorio: Repositorio, registrar: Registrar, solicitud: Request
) -> VerificacionRespuesta:
    await registrar.ejecutar(
        NuevoEvento(
            "consulta_auditoria",
            "Verificación de la cadena de auditoría",
            ip_de(solicitud),
            UUID(auditor.id_usuario),
            datos_nuevos={"operacion": "verificar_cadena"},
        )
    )
    resultado = await VerificarCadena(repositorio).ejecutar()
    return VerificacionRespuesta(**vars(resultado))


@router.get("/reportes/{formato}")
async def exportar(
    formato: Literal["csv", "pdf"],
    auditor: Auditor,
    repositorio: Repositorio,
    registrar: Registrar,
    solicitud: Request,
    id_usuario: UUID | None = None,
    tipo_evento: Annotated[str | None, Query(max_length=50)] = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
) -> Response:
    filtro = FiltroEventos(id_usuario, tipo_evento, desde, hasta)
    resultado = await repositorio.consultar(filtro, 0, None)
    contenido = (
        exportar_csv(resultado.eventos) if formato == "csv" else exportar_pdf(resultado.eventos)
    )
    evento = await registrar.ejecutar(
        NuevoEvento(
            "exportacion_reporte",
            "Exportación de reporte de auditoría",
            ip_de(solicitud),
            UUID(auditor.id_usuario),
            datos_nuevos=filtro.como_datos() | {"formato": formato, "total": resultado.total},
        )
    )
    await repositorio.guardar_reporte(evento.id_evento, formato, resultado.total)
    return Response(
        contenido,
        media_type="text/csv" if formato == "csv" else "application/pdf",
        headers={"Content-Disposition": f'attachment; filename="auditoria.{formato}"'},
    )


@router.post("/eventos/{id_evento}/observaciones", status_code=201)
async def observar(
    id_evento: UUID,
    datos: ObservacionEntrada,
    auditor: Auditor,
    repositorio: Repositorio,
    registrar: Registrar,
    solicitud: Request,
) -> EventoRespuesta:
    if not await repositorio.existe(id_evento):
        raise ErrorNoEncontrado("El evento de auditoría no existe.")
    evento = await registrar.ejecutar(
        NuevoEvento(
            "observacion_auditoria",
            "Observación de revisión",
            ip_de(solicitud),
            UUID(auditor.id_usuario),
            datos_nuevos={"id_evento_revisado": str(id_evento), "observacion": datos.texto},
        )
    )
    return EventoRespuesta.de(evento)


@router.api_route("/eventos/{resto:path}", methods=["PUT", "PATCH", "DELETE"])
@router.api_route("/eventos", methods=["PUT", "PATCH", "DELETE"])
async def impedir_modificacion(
    usuario: Annotated[UsuarioAutenticado, Depends(usuario_actual)],
    registrar: Registrar,
    solicitud: Request,
    resto: str = "",
) -> None:
    await _auditar_escritura(usuario, registrar, solicitud)
    raise ErrorPermiso("La bitácora es de solo lectura.", regla="RN-21")
