"""Casos de uso de acceso: inicio de sesión (RF-04, RNF-02), renovación y perfil."""

from dataclasses import dataclass
from uuid import UUID
from zoneinfo import ZoneInfo

from app.application.puertos import (
    Cifrador,
    EmisorTokens,
    EventoAuditoria,
    FabricaUnidadDeTrabajo,
    HasherContrasenas,
    PublicadorAuditoria,
    Reloj,
    SegundoFactor,
    TokenEmitido,
    UnidadDeTrabajo,
    Usuario,
)
from app.domain.cuenta import (
    DURACION_BLOQUEO,
    INTENTOS_MAXIMOS,
    EstadoCuenta,
    EventoCuenta,
    bloqueo_vencido,
    transicionar,
)
from app.domain.errores import ErrorNoAutenticado, ErrorNoEncontrado, ErrorPermiso
from app.domain.identidad import enmascarar_cedula

_ZONA = ZoneInfo("America/Guayaquil")

# Estados con credenciales correctas que aun así no pueden iniciar sesión.
_ESTADOS_SIN_ACCESO: dict[EstadoCuenta, tuple[str, str, str | None]] = {
    EstadoCuenta.PENDIENTE_VERIFICACION: (
        "CUENTA_PENDIENTE_VERIFICACION",
        "Tu identidad aún se está verificando. Te avisaremos por correo.",
        "RN-02",
    ),
    EstadoCuenta.PENDIENTE_ACTIVACION: (
        "CUENTA_PENDIENTE_ACTIVACION",
        "Activa tu cuenta con el código que enviamos a tu correo.",
        "RN-04",
    ),
    EstadoCuenta.SUSPENDIDA: (
        "CUENTA_SUSPENDIDA",
        "Tu cuenta está suspendida. Comunícate con el establecimiento.",
        "RN-19",
    ),
    EstadoCuenta.RECHAZADA: (
        "CUENTA_RECHAZADA",
        "El registro de esta cuenta fue rechazado.",
        "RN-02",
    ),
}


@dataclass(frozen=True)
class SolicitudAcceso:
    correo: str
    contrasena: str
    ip_origen: str
    codigo_totp: str | None = None


@dataclass(frozen=True)
class ResultadoAcceso:
    usuario: Usuario | None = None
    token: TokenEmitido | None = None
    segundo_factor_requerido: bool = False
    enrolamiento_uri: str | None = None
    enrolamiento_secreto: str | None = None


@dataclass(frozen=True)
class Perfil:
    usuario: Usuario
    nombres: str
    apellidos: str
    cedula_enmascarada: str


class IniciarSesion:
    def __init__(
        self,
        unidad: FabricaUnidadDeTrabajo,
        auditoria: PublicadorAuditoria,
        hasher: HasherContrasenas,
        emisor: EmisorTokens,
        segundo_factor: SegundoFactor,
        cifrador: Cifrador,
        reloj: Reloj,
    ) -> None:
        self._unidad = unidad
        self._auditoria = auditoria
        self._hasher = hasher
        self._emisor = emisor
        self._totp = segundo_factor
        self._cifrador = cifrador
        self._reloj = reloj

    async def ejecutar(self, solicitud: SolicitudAcceso) -> ResultadoAcceso:
        ahora = self._reloj()
        async with self._unidad() as uow:
            usuario = await uow.usuarios.por_correo(solicitud.correo, bloquear=True)
            if usuario is None:
                await self._fallo(uow, None, solicitud, "correo no registrado")
                raise _credenciales_invalidas()

            if usuario.estado_cuenta is EstadoCuenta.BLOQUEADA:
                if not bloqueo_vencido(usuario.bloqueo_hasta, ahora):
                    await self._fallo(uow, usuario, solicitud, "cuenta bloqueada")
                    raise self._cuenta_bloqueada(usuario)
                usuario.estado_cuenta = transicionar(
                    usuario.estado_cuenta, EventoCuenta.FIN_BLOQUEO
                )
                usuario.intentos_fallidos = 0
                usuario.bloqueo_hasta = None

            valida = await self._hasher.verificar(solicitud.contrasena, usuario.contrasena_hash)
            if valida and usuario.segundo_factor:
                pendiente = await self._segundo_factor(uow, usuario, solicitud)
                if pendiente is not None:
                    return pendiente
                valida = self._totp.verificar(
                    self._cifrador.descifrar(usuario.totp_secreto_cifrado or ""),
                    solicitud.codigo_totp or "",
                    ahora,
                )
            if not valida:
                await self._registrar_intento_fallido(uow, usuario, solicitud)

            sin_acceso = _ESTADOS_SIN_ACCESO.get(usuario.estado_cuenta)
            if sin_acceso:
                await uow.usuarios.guardar(usuario)
                await uow.confirmar()
                codigo, mensaje, regla = sin_acceso
                raise ErrorPermiso(mensaje, codigo=codigo, regla=regla)

            usuario.intentos_fallidos = 0
            usuario.ultimo_acceso = ahora
            await uow.usuarios.guardar(usuario)
            await self._auditoria.publicar(
                EventoAuditoria(
                    "acceso_exitoso",
                    f"Inicio de sesión de {usuario.rol}",
                    solicitud.ip_origen,
                    usuario.id_usuario,
                )
            )
            await uow.confirmar()
        return ResultadoAcceso(usuario, self._emisor.emitir(usuario.id_usuario, usuario.rol, ahora))

    async def _segundo_factor(
        self, uow: UnidadDeTrabajo, usuario: Usuario, solicitud: SolicitudAcceso
    ) -> ResultadoAcceso | None:
        """Pide el código TOTP; en el primer acceso, enrola el autenticador del usuario."""
        if usuario.totp_secreto_cifrado is None:
            secreto = self._totp.nuevo_secreto()
            usuario.totp_secreto_cifrado = self._cifrador.cifrar(secreto)
            await uow.usuarios.guardar(usuario)
            await uow.confirmar()
            return ResultadoAcceso(
                segundo_factor_requerido=True,
                enrolamiento_uri=self._totp.uri(secreto, usuario.correo),
                enrolamiento_secreto=secreto,
            )
        if not solicitud.codigo_totp:
            return ResultadoAcceso(segundo_factor_requerido=True)
        return None

    async def _registrar_intento_fallido(
        self, uow: UnidadDeTrabajo, usuario: Usuario, solicitud: SolicitudAcceso
    ) -> None:
        """RF-04: al tercer intento fallido consecutivo la cuenta se bloquea 15 minutos."""
        usuario.intentos_fallidos += 1
        await self._fallo(uow, usuario, solicitud, f"intento {usuario.intentos_fallidos}")
        bloquear = (
            usuario.intentos_fallidos >= INTENTOS_MAXIMOS
            and usuario.estado_cuenta is EstadoCuenta.ACTIVA
        )
        if bloquear:
            usuario.estado_cuenta = transicionar(
                usuario.estado_cuenta, EventoCuenta.ACCESO_FALLIDO_TERCERO
            )
            usuario.bloqueo_hasta = self._reloj() + DURACION_BLOQUEO
            await self._auditoria.publicar(
                EventoAuditoria(
                    "bloqueo_por_intentos",
                    "Cuenta bloqueada 15 minutos por 3 intentos fallidos",
                    solicitud.ip_origen,
                    usuario.id_usuario,
                    datos_nuevos={"bloqueo_hasta": usuario.bloqueo_hasta.isoformat()},
                )
            )
        await uow.usuarios.guardar(usuario)
        await uow.confirmar()
        raise self._cuenta_bloqueada(usuario) if bloquear else _credenciales_invalidas()

    async def _fallo(
        self,
        uow: UnidadDeTrabajo,
        usuario: Usuario | None,
        solicitud: SolicitudAcceso,
        detalle: str,
    ) -> None:
        await self._auditoria.publicar(
            EventoAuditoria(
                "acceso_fallido",
                f"Inicio de sesión fallido ({detalle})",
                solicitud.ip_origen,
                usuario.id_usuario if usuario else None,
                datos_nuevos={"correo": solicitud.correo},
            )
        )
        if usuario is None:
            await uow.confirmar()

    @staticmethod
    def _cuenta_bloqueada(usuario: Usuario) -> ErrorPermiso:
        hasta = (
            usuario.bloqueo_hasta.astimezone(_ZONA).strftime("%H:%M")
            if usuario.bloqueo_hasta
            else ""
        )
        return ErrorPermiso(
            "Tu cuenta está bloqueada por 3 intentos fallidos hasta las "
            f"{hasta} (hora de Ecuador).",
            codigo="CUENTA_BLOQUEADA",
            regla="RNF-02",
        )


def _credenciales_invalidas() -> ErrorNoAutenticado:
    return ErrorNoAutenticado(
        "El correo o la contraseña no son correctos.", codigo="CREDENCIALES_INVALIDAS"
    )


class RenovarSesion:
    """Renueva el token mientras haya actividad; tras 30 min sin renovar, expira (RF-04)."""

    def __init__(self, unidad: FabricaUnidadDeTrabajo, emisor: EmisorTokens, reloj: Reloj) -> None:
        self._unidad = unidad
        self._emisor = emisor
        self._reloj = reloj

    async def ejecutar(self, id_usuario: UUID) -> tuple[Usuario, TokenEmitido]:
        async with self._unidad() as uow:
            usuario = await uow.usuarios.por_id(id_usuario)
        if usuario is None or usuario.estado_cuenta not in (
            EstadoCuenta.ACTIVA,
            EstadoCuenta.PAUSADA,
        ):
            raise ErrorNoAutenticado(
                "Tu sesión ya no es válida. Vuelve a iniciar sesión.", codigo="SESION_REVOCADA"
            )
        return usuario, self._emisor.emitir(usuario.id_usuario, usuario.rol, self._reloj())


class ConsultarPerfil:
    def __init__(self, unidad: FabricaUnidadDeTrabajo) -> None:
        self._unidad = unidad

    async def ejecutar(self, id_usuario: UUID) -> Perfil:
        async with self._unidad() as uow:
            usuario = await uow.usuarios.por_id(id_usuario)
            if usuario is None:
                raise ErrorNoEncontrado("El usuario no existe.")
            persona = await uow.personas.por_id(usuario.id_persona)
        return Perfil(
            usuario, persona.nombres, persona.apellidos, enmascarar_cedula(persona.cedula_ultimos4)
        )


class CerrarSesion:
    """El token es de vida corta y la SPA lo descarta; el cierre queda auditado."""

    def __init__(self, auditoria: PublicadorAuditoria) -> None:
        self._auditoria = auditoria

    async def ejecutar(self, id_usuario: UUID, ip_origen: str) -> None:
        await self._auditoria.publicar(
            EventoAuditoria("cierre_sesion", "Cierre de sesión", ip_origen, id_usuario)
        )
