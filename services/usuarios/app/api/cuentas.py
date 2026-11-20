"""Endpoints de cuentas (IUsuarios): registro, activación, sesión y perfil."""

from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, EmailStr, Field

from app.api.composicion import (
    Auditoria,
    CifradorDep,
    IpOrigen,
    RelojDep,
    Unidad,
    obtener_correo,
    obtener_emisor,
    obtener_hasher,
    obtener_identidad,
    obtener_segundo_factor,
)
from app.api.dependencias import usuario_actual
from app.application.acceso import (
    CerrarSesion,
    ConsultarPerfil,
    IniciarSesion,
    RenovarSesion,
    SolicitudAcceso,
)
from app.application.cuentas import (
    ActivarCuenta,
    Dependencias,
    ReenviarCodigo,
    RegistrarJugador,
    SolicitudRegistro,
)
from app.application.puertos import (
    EmisorTokens,
    HasherContrasenas,
    SegundoFactor,
    ServicioCorreo,
    ServicioIdentidad,
    TokenEmitido,
    Usuario,
)
from app.application.seguridad import Rol, UsuarioAutenticado
from app.domain.cuenta import EstadoCuenta

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

Identidad = Annotated[ServicioIdentidad, Depends(obtener_identidad)]
Correo = Annotated[ServicioCorreo, Depends(obtener_correo)]
Hasher = Annotated[HasherContrasenas, Depends(obtener_hasher)]
Emisor = Annotated[EmisorTokens, Depends(obtener_emisor)]
Totp = Annotated[SegundoFactor, Depends(obtener_segundo_factor)]
Sesion = Annotated[UsuarioAutenticado, Depends(usuario_actual)]

NOMBRE = r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü' -]+$"


def obtener_dependencias(
    unidad: Unidad, auditoria: Auditoria, cifrador: CifradorDep, correo: Correo, reloj: RelojDep
) -> Dependencias:
    return Dependencias(unidad, auditoria, cifrador, correo, reloj)


Deps = Annotated[Dependencias, Depends(obtener_dependencias)]


# ------------------------------------------------------------------ esquemas
class RegistroEntrada(BaseModel):
    nombres: str = Field(min_length=1, max_length=60, pattern=NOMBRE)
    apellidos: str = Field(min_length=1, max_length=60, pattern=NOMBRE)
    cedula: str = Field(min_length=1, max_length=10)
    fecha_nacimiento: date
    correo: EmailStr = Field(max_length=100)
    nombre_usuario: str = Field(min_length=3, max_length=40, pattern=r"^[a-z0-9._-]+$")
    contrasena: str = Field(min_length=1, max_length=128)
    consentimiento_datos: bool


class RegistroRespuesta(BaseModel):
    id_usuario: UUID
    estado_cuenta: EstadoCuenta
    mensaje: str


class ActivacionEntrada(BaseModel):
    correo: EmailStr
    codigo: str = Field(pattern=r"^\d{6}$")


class ActivacionRespuesta(BaseModel):
    estado_cuenta: Literal["activa"] = "activa"
    saldo_promocional: int
    bono_acreditado: bool


class CorreoEntrada(BaseModel):
    correo: EmailStr


class AccesoEntrada(BaseModel):
    correo: EmailStr
    contrasena: str = Field(min_length=1, max_length=128)
    codigo_totp: str | None = Field(default=None, pattern=r"^\d{6}$")


class UsuarioSesionRespuesta(BaseModel):
    id_usuario: UUID
    nombre_usuario: str
    rol: Rol
    estado_cuenta: EstadoCuenta

    @classmethod
    def de(cls, usuario: Usuario) -> "UsuarioSesionRespuesta":
        return cls(
            id_usuario=usuario.id_usuario,
            nombre_usuario=usuario.nombre_usuario,
            rol=usuario.rol,
            estado_cuenta=usuario.estado_cuenta,
        )


class Enrolamiento(BaseModel):
    uri: str
    secreto: str


class AccesoRespuesta(BaseModel):
    segundo_factor_requerido: bool = False
    enrolamiento: Enrolamiento | None = None
    token_acceso: str | None = None
    tipo_token: Literal["Bearer"] = "Bearer"  # noqa: S105 - esquema de autorización
    expira_en: datetime | None = None
    usuario: UsuarioSesionRespuesta | None = None

    @classmethod
    def con_token(cls, usuario: Usuario, token: TokenEmitido) -> "AccesoRespuesta":
        return cls(
            token_acceso=token.token,
            expira_en=token.expira,
            usuario=UsuarioSesionRespuesta.de(usuario),
        )


class PerfilRespuesta(UsuarioSesionRespuesta):
    correo: str
    nombres: str
    apellidos: str
    cedula_enmascarada: str
    ultimo_acceso: datetime | None


# ------------------------------------------------------------------ rutas públicas
@router.post("/registro", response_model=RegistroRespuesta, status_code=201)
async def registrar(
    cuerpo: RegistroEntrada,
    deps: Deps,
    identidad: Identidad,
    hasher: Hasher,
    ip: IpOrigen,
    respuesta: Response,
) -> RegistroRespuesta:
    """RF-01 y RF-02. 201 si queda pendiente de activación; 202 si espera la verificación."""
    resultado = await RegistrarJugador(deps, identidad, hasher).ejecutar(
        SolicitudRegistro(**cuerpo.model_dump(), ip_origen=ip)
    )
    if resultado.estado_cuenta is EstadoCuenta.PENDIENTE_VERIFICACION:
        respuesta.status_code = 202
        mensaje = (
            "Recibimos tu registro. El servicio de identidad no respondió a tiempo: "
            "te enviaremos el código de activación cuando confirme tus datos."
        )
    else:
        mensaje = "Te enviamos un código de 6 dígitos a tu correo. Vence en 15 minutos."
    return RegistroRespuesta(
        id_usuario=resultado.id_usuario, estado_cuenta=resultado.estado_cuenta, mensaje=mensaje
    )


@router.post("/activacion", response_model=ActivacionRespuesta)
async def activar(cuerpo: ActivacionEntrada, deps: Deps, ip: IpOrigen) -> ActivacionRespuesta:
    """RF-03: activa la cuenta y acredita 150 fichas promocionales (RN-04, RN-05)."""
    resultado = await ActivarCuenta(deps).ejecutar(cuerpo.correo, cuerpo.codigo, ip)
    return ActivacionRespuesta(
        saldo_promocional=resultado.saldo_promocional, bono_acreditado=resultado.bono_acreditado
    )


@router.post("/activacion/reenvio", status_code=202)
async def reenviar_codigo(cuerpo: CorreoEntrada, deps: Deps, ip: IpOrigen) -> dict[str, str]:
    await ReenviarCodigo(deps).ejecutar(cuerpo.correo, ip)
    return {"mensaje": "Si hay una activación pendiente para ese correo, enviamos un código nuevo."}


@router.post("/sesion", response_model=AccesoRespuesta, response_model_exclude_none=True)
async def iniciar_sesion(
    cuerpo: AccesoEntrada,
    unidad: Unidad,
    auditoria: Auditoria,
    hasher: Hasher,
    emisor: Emisor,
    totp: Totp,
    cifrador: CifradorDep,
    reloj: RelojDep,
    ip: IpOrigen,
) -> AccesoRespuesta:
    """RF-04. Si el rol exige segundo factor, responde ``segundo_factor_requerido``."""
    caso = IniciarSesion(unidad, auditoria, hasher, emisor, totp, cifrador, reloj)
    resultado = await caso.ejecutar(
        SolicitudAcceso(cuerpo.correo, cuerpo.contrasena, ip, cuerpo.codigo_totp)
    )
    if resultado.token is None or resultado.usuario is None:
        enrolamiento = None
        if resultado.enrolamiento_uri and resultado.enrolamiento_secreto:
            enrolamiento = Enrolamiento(
                uri=resultado.enrolamiento_uri, secreto=resultado.enrolamiento_secreto
            )
        return AccesoRespuesta(segundo_factor_requerido=True, enrolamiento=enrolamiento)
    return AccesoRespuesta.con_token(resultado.usuario, resultado.token)


# ------------------------------------------------------------------ rutas con sesión
@router.post("/sesion/renovar", response_model=AccesoRespuesta, response_model_exclude_none=True)
async def renovar_sesion(
    sesion: Sesion, unidad: Unidad, emisor: Emisor, reloj: RelojDep
) -> AccesoRespuesta:
    """La SPA renueva mientras hay actividad; sin renovar, la sesión expira a los 30 min."""
    usuario, token = await RenovarSesion(unidad, emisor, reloj).ejecutar(UUID(sesion.id_usuario))
    return AccesoRespuesta.con_token(usuario, token)


@router.post("/sesion/cierre", status_code=204)
async def cerrar_sesion(sesion: Sesion, auditoria: Auditoria, ip: IpOrigen) -> Response:
    await CerrarSesion(auditoria).ejecutar(UUID(sesion.id_usuario), ip)
    return Response(status_code=204)


@router.get("/yo", response_model=PerfilRespuesta)
async def perfil(sesion: Sesion, unidad: Unidad) -> PerfilRespuesta:
    datos = await ConsultarPerfil(unidad).ejecutar(UUID(sesion.id_usuario))
    base = UsuarioSesionRespuesta.de(datos.usuario).model_dump()
    return PerfilRespuesta(
        **base,
        correo=datos.usuario.correo,
        nombres=datos.nombres,
        apellidos=datos.apellidos,
        cedula_enmascarada=datos.cedula_enmascarada,
        ultimo_acceso=datos.usuario.ultimo_acceso,
    )
