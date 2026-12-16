"""Búsqueda de jugadores y cambios del estado de cuenta (RF-12)."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from pydantic import BaseModel, StringConstraints
from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.composicion import Auditoria, IpOrigen, RelojDep, obtener_cifrador
from app.api.dependencias import requiere_roles, requiere_servicio_interno, usuario_actual
from app.application.puertos import Cifrador, EventoAuditoria
from app.application.seguridad import UsuarioAutenticado
from app.domain.cuenta import EstadoCuenta, EventoCuenta, transicionar
from app.domain.errores import ErrorNoAutenticado, ErrorNoEncontrado, ErrorPermiso
from app.infrastructure.bd import obtener_sesion
from app.infrastructure.modelos import (
    BilleteraModelo,
    PersonaModelo,
    RolModelo,
    TransaccionModelo,
    UsuarioModelo,
    UsuarioRolModelo,
)

router = APIRouter(tags=["administración de usuarios"])
Admin = Annotated[UsuarioAutenticado, Depends(requiere_roles("administrador"))]
Conexion = Annotated[AsyncSession, Depends(obtener_sesion)]


class JugadorResumen(BaseModel):
    id_usuario: UUID
    nombre_usuario: str
    cedula: str
    estado: EstadoCuenta


class CambioEstado(BaseModel):
    accion: Literal["suspender", "reactivar"]
    motivo: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=250)]


async def _autorizar_cambio(
    usuario: UUID,
    actor: Annotated[UsuarioAutenticado, Depends(usuario_actual)],
    auditoria: Auditoria,
    ip: IpOrigen,
) -> UsuarioAutenticado:
    if actor.rol != "administrador":
        await auditoria.publicar(
            EventoAuditoria(
                "intento_no_autorizado",
                "Intento de cambiar el estado de un jugador",
                ip,
                UUID(actor.id_usuario),
                datos_nuevos={"id_jugador": str(usuario), "rol": actor.rol},
            )
        )
        raise ErrorPermiso(
            "Solo el administrador puede cambiar el estado de un jugador.", regla="RN-19"
        )
    return actor


def _jugadores() -> Select[UsuarioModelo, str]:
    return (
        select(UsuarioModelo, PersonaModelo.cedula_ultimos4)
        .join(PersonaModelo, PersonaModelo.id_persona == UsuarioModelo.id_persona)
        .join(UsuarioRolModelo, UsuarioRolModelo.id_usuario == UsuarioModelo.id_usuario)
        .join(RolModelo)
        .where(RolModelo.nombre_rol == "jugador", UsuarioRolModelo.estado_asignacion == "vigente")
    )


@router.get("/usuarios/administracion/jugadores")
async def listar(
    _: Admin,
    db: Conexion,
    cifrador: Annotated[Cifrador, Depends(obtener_cifrador)],
    buscar: Annotated[str, Query(max_length=80)] = "",
    pagina: Annotated[int, Query(ge=1, le=10000)] = 1,
) -> list[JugadorResumen]:
    consulta = _jugadores()
    termino = buscar.strip()
    if termino:
        consulta = consulta.where(
            or_(
                UsuarioModelo.nombre_usuario.icontains(termino, autoescape=True),
                PersonaModelo.cedula_ultimos4 == termino,
                PersonaModelo.cedula_hash == cifrador.hash_cedula(termino),
            )
        )
    filas = await db.execute(
        consulta.order_by(UsuarioModelo.nombre_usuario).offset((pagina - 1) * 25).limit(25)
    )
    return [
        JugadorResumen(
            id_usuario=u.id_usuario,
            nombre_usuario=u.nombre_usuario,
            cedula=f"******{ultimos}",
            estado=EstadoCuenta(u.estado_cuenta),
        )
        for u, ultimos in filas
    ]


@router.patch("/usuarios/administracion/jugadores/{usuario}")
async def cambiar(
    usuario: UUID,
    datos: CambioEstado,
    admin: Annotated[UsuarioAutenticado, Depends(_autorizar_cambio)],
    db: Conexion,
    auditoria: Auditoria,
    reloj: RelojDep,
    ip: IpOrigen,
) -> dict[str, EstadoCuenta]:
    async with db.begin():
        await db.scalar(
            select(BilleteraModelo).where(BilleteraModelo.id_usuario == usuario).with_for_update()
        )
        fila = await db.scalar(
            _jugadores()
            .where(UsuarioModelo.id_usuario == usuario)
            .with_for_update(of=UsuarioModelo)
        )
        if fila is None:
            raise ErrorNoEncontrado("El jugador no existe.")
        anterior = EstadoCuenta(fila.estado_cuenta)
        estado = transicionar(anterior, EventoCuenta(datos.accion))
        fila.estado_cuenta = estado
        suspendida = estado is EstadoCuenta.SUSPENDIDA
        if suspendida:
            fila.sesiones_revocadas_desde = reloj()
        await db.flush()
        await auditoria.publicar(
            EventoAuditoria(
                "suspension_cuenta" if suspendida else "reactivacion_cuenta",
                "Cambio administrativo del estado de cuenta",
                ip,
                usuario,
                datos_anteriores={"estado": anterior},
                datos_nuevos={
                    "estado": estado,
                    "motivo": datos.motivo,
                    "id_admin": str(admin.id_usuario),
                },
            )
        )
    return {"estado": estado}


@router.get(
    "/interno/sesiones/{usuario}",
    status_code=204,
    dependencies=[Depends(requiere_servicio_interno)],
)
async def verificar_sesion(usuario: UUID, emitido: float, db: Conexion) -> Response:
    cuenta = await db.get(UsuarioModelo, usuario)
    if (
        cuenta is None
        or cuenta.estado_cuenta == EstadoCuenta.SUSPENDIDA
        or (
            cuenta.sesiones_revocadas_desde is not None
            and emitido <= cuenta.sesiones_revocadas_desde.timestamp()
        )
    ):
        raise ErrorNoAutenticado("La sesión fue revocada.", codigo="SESION_REVOCADA")
    return Response(status_code=204)


@router.get("/interno/estadisticas", dependencies=[Depends(requiere_servicio_interno)])
async def estadisticas(desde: datetime, hasta: datetime, db: Conexion) -> dict[str, int]:
    jugadores = _jugadores().where(
        UsuarioModelo.fecha_registro >= desde, UsuarioModelo.fecha_registro < hasta
    )
    usuarios = await db.scalar(select(func.count()).select_from(jugadores.subquery()))
    fichas = await db.scalar(
        select(func.coalesce(func.sum(TransaccionModelo.monto_fichas), 0)).where(
            TransaccionModelo.tipo_transaccion == "compra",
            TransaccionModelo.fecha_transaccion >= desde,
            TransaccionModelo.fecha_transaccion < hasta,
        )
    )
    return {"usuarios_registrados": int(usuarios or 0), "fichas_compradas": int(fichas or 0)}
