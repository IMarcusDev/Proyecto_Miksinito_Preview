"""Casos de uso de la cuenta: registro (RF-01, RF-02), verificación diferida y activación."""

import hmac
import logging
import uuid
from dataclasses import dataclass
from datetime import date
from uuid import UUID

from app.application.puertos import (
    Billetera,
    Cifrador,
    CodigoActivacion,
    EventoAuditoria,
    FabricaUnidadDeTrabajo,
    HasherContrasenas,
    Persona,
    PublicadorAuditoria,
    Reloj,
    ServicioCorreo,
    ServicioIdentidad,
    Transaccion,
    UnidadDeTrabajo,
    Usuario,
)
from app.domain.activacion import (
    BONO_ACTIVACION,
    VIGENCIA_CODIGO,
    EstadoCodigo,
    generar_codigo,
)
from app.domain.billetera import ZONA_ECUADOR, TipoFicha, TipoTransaccion
from app.domain.cuenta import EstadoCuenta, EventoCuenta, transicionar, validar_contrasena
from app.domain.errores import (
    ErrorConflicto,
    ErrorDominio,
    ErrorReglaNegocio,
    ErrorServicioExterno,
    ErrorValidacion,
)
from app.domain.identidad import (
    enmascarar_cedula,
    validar_cedula,
    verificar_mayoria_de_edad,
)

_registro = logging.getLogger(__name__)


@dataclass(frozen=True)
class SolicitudRegistro:
    nombres: str
    apellidos: str
    cedula: str
    fecha_nacimiento: date
    correo: str
    nombre_usuario: str
    contrasena: str
    consentimiento_datos: bool
    ip_origen: str


@dataclass(frozen=True)
class ResultadoRegistro:
    id_usuario: UUID
    estado_cuenta: EstadoCuenta


@dataclass(frozen=True)
class ResultadoActivacion:
    id_usuario: UUID
    saldo_promocional: int
    bono_acreditado: bool


@dataclass(frozen=True)
class Dependencias:
    """Puertos que comparten los casos de uso de la cuenta."""

    unidad: FabricaUnidadDeTrabajo
    auditoria: PublicadorAuditoria
    cifrador: Cifrador
    correo: ServicioCorreo
    reloj: Reloj


async def emitir_codigo(
    uow: UnidadDeTrabajo, dependencias: Dependencias, usuario: Usuario, ip_origen: str
) -> str:
    """Invalida los códigos previos, guarda el hash de uno nuevo y lo audita."""
    ahora = dependencias.reloj()
    codigo = generar_codigo()
    await uow.codigos.invalidar_de(usuario.id_usuario)
    await uow.codigos.agregar(
        CodigoActivacion(
            id_codigo=uuid.uuid4(),
            id_usuario=usuario.id_usuario,
            codigo_hash=dependencias.cifrador.hash_codigo(usuario.id_usuario, codigo),
            fecha_emision=ahora,
            fecha_expiracion=ahora + VIGENCIA_CODIGO,
        )
    )
    await dependencias.auditoria.publicar(
        EventoAuditoria(
            "codigo_activacion_enviado",
            "Código de activación enviado al correo registrado",
            ip_origen,
            usuario.id_usuario,
        )
    )
    return codigo


async def enviar_codigo(
    dependencias: Dependencias, usuario: Usuario, nombre: str, codigo: str
) -> None:
    """Se envía después de confirmar la transacción; si falla, el jugador puede pedir otro."""
    try:
        await dependencias.correo.enviar_codigo(usuario.correo, nombre, codigo)
    except Exception:
        _registro.exception("no se pudo enviar el código de activación")


class RegistrarJugador:
    """RF-01 y RF-02: formato → dígito verificador → edad → duplicados → identidad."""

    def __init__(
        self,
        dependencias: Dependencias,
        identidad: ServicioIdentidad,
        hasher: HasherContrasenas,
    ) -> None:
        self._d = dependencias
        self._identidad = identidad
        self._hasher = hasher

    async def ejecutar(self, solicitud: SolicitudRegistro) -> ResultadoRegistro:
        try:
            self._validar_formulario(solicitud)
            hoy = self._d.reloj().astimezone(ZONA_ECUADOR).date()
            verificar_mayoria_de_edad(solicitud.fecha_nacimiento, hoy)
            cedula_hash = self._d.cifrador.hash_cedula(solicitud.cedula)
            async with self._d.unidad() as uow:
                await self._verificar_duplicados(uow, solicitud, cedula_hash)
            identidad_confirmada = await self._consultar_identidad(solicitud)
        except ErrorDominio as error:
            await self._auditar_rechazo(solicitud, error)
            raise

        contrasena_hash = await self._hasher.generar(solicitud.contrasena)
        async with self._d.unidad() as uow:
            await self._verificar_duplicados(uow, solicitud, cedula_hash)
            persona, usuario = self._crear(
                solicitud, cedula_hash, contrasena_hash, identidad_confirmada
            )
            await uow.personas.agregar(persona)
            await uow.usuarios.agregar(usuario)
            codigo = None
            if identidad_confirmada:
                codigo = await emitir_codigo(uow, self._d, usuario, solicitud.ip_origen)
            await self._d.auditoria.publicar(
                EventoAuditoria(
                    "registro_aceptado",
                    "Registro de jugador aceptado"
                    if identidad_confirmada
                    else "Registro pendiente: el servicio de identidad no respondió",
                    solicitud.ip_origen,
                    usuario.id_usuario,
                    datos_nuevos={
                        "estado_cuenta": usuario.estado_cuenta,
                        "cedula": enmascarar_cedula(persona.cedula_ultimos4),
                    },
                )
            )
            await uow.confirmar()
        if codigo:
            await enviar_codigo(self._d, usuario, solicitud.nombres, codigo)
        return ResultadoRegistro(usuario.id_usuario, usuario.estado_cuenta)

    @staticmethod
    def _validar_formulario(solicitud: SolicitudRegistro) -> None:
        if not solicitud.consentimiento_datos:
            raise ErrorValidacion(
                "Debes aceptar el tratamiento de tus datos personales para registrarte.",
                codigo="CONSENTIMIENTO_REQUERIDO",
                regla="RNF-04",
            )
        validar_contrasena(solicitud.contrasena)
        validar_cedula(solicitud.cedula)

    @staticmethod
    async def _verificar_duplicados(
        uow: UnidadDeTrabajo, solicitud: SolicitudRegistro, cedula_hash: str
    ) -> None:
        if await uow.personas.existe_cedula(cedula_hash):
            raise ErrorConflicto(
                "Ya existe una cuenta con esta cédula.", codigo="CEDULA_REGISTRADA", regla="RN-03"
            )
        if await uow.usuarios.existe_correo(solicitud.correo):
            raise ErrorConflicto(
                "Ya existe una cuenta con este correo.", codigo="CORREO_REGISTRADO", regla="RN-03"
            )
        if await uow.usuarios.existe_nombre_usuario(solicitud.nombre_usuario):
            raise ErrorConflicto(
                "Ese nombre de usuario ya está en uso. Elige otro.", codigo="NOMBRE_USUARIO_EN_USO"
            )

    async def _consultar_identidad(self, solicitud: SolicitudRegistro) -> bool:
        """True si se confirma; False si no respondió (queda pendiente); error si no coincide."""
        try:
            resultado = await self._identidad.verificar(
                solicitud.cedula, solicitud.fecha_nacimiento
            )
        except ErrorServicioExterno:
            return False
        if not resultado.coincide:
            raise ErrorReglaNegocio(
                "El servicio de identidad no confirmó la cédula con esa fecha de nacimiento.",
                codigo="IDENTIDAD_NO_CONFIRMADA",
                regla="RN-02",
            )
        return True

    def _crear(
        self,
        solicitud: SolicitudRegistro,
        cedula_hash: str,
        contrasena_hash: str,
        confirmada: bool,
    ) -> tuple[Persona, Usuario]:
        ahora = self._d.reloj()
        cifrar = self._d.cifrador.cifrar
        persona = Persona(
            id_persona=uuid.uuid4(),
            cedula_cifrada=cifrar(solicitud.cedula),
            cedula_hash=cedula_hash,
            cedula_ultimos4=solicitud.cedula[-4:],
            nombres=solicitud.nombres.strip(),
            apellidos=solicitud.apellidos.strip(),
            fecha_nacimiento_cifrada=cifrar(solicitud.fecha_nacimiento.isoformat()),
            estado_verificacion="verificada" if confirmada else "pendiente",
            fecha_verificacion=ahora if confirmada else None,
        )
        estado = EstadoCuenta.PENDIENTE_VERIFICACION
        if confirmada:
            estado = transicionar(estado, EventoCuenta.VERIFICACION_APROBADA)
        usuario = Usuario(
            id_usuario=uuid.uuid4(),
            id_persona=persona.id_persona,
            correo=solicitud.correo,
            nombre_usuario=solicitud.nombre_usuario,
            contrasena_hash=contrasena_hash,
            estado_cuenta=estado,
            rol="jugador",
            segundo_factor=False,
            consentimiento_datos=True,
            fecha_registro=ahora,
        )
        return persona, usuario

    async def _auditar_rechazo(self, solicitud: SolicitudRegistro, error: ErrorDominio) -> None:
        cedula = solicitud.cedula
        await self._d.auditoria.publicar(
            EventoAuditoria(
                "registro_rechazado",
                f"Registro rechazado: {error.mensaje}",
                solicitud.ip_origen,
                datos_nuevos={
                    "motivo": error.codigo,
                    "regla": error.regla,
                    "cedula": enmascarar_cedula(cedula[-4:]) if len(cedula) >= 4 else "n/d",
                    "correo": solicitud.correo,
                },
            )
        )


class ReintentarVerificaciones:
    """Reintento en segundo plano de las cuentas pendientes de verificación (RF-02)."""

    def __init__(self, dependencias: Dependencias, identidad: ServicioIdentidad) -> None:
        self._d = dependencias
        self._identidad = identidad

    async def ejecutar(self, limite: int = 20) -> int:
        """Procesa hasta ``limite`` cuentas y devuelve cuántas resolvió."""
        async with self._d.unidad() as uow:
            pendientes = await uow.usuarios.pendientes_de_verificacion(limite)
        resueltas = 0
        for pendiente in pendientes:
            resueltas += await self._procesar(pendiente.id_usuario)
        return resueltas

    async def _procesar(self, id_usuario: UUID) -> int:
        async with self._d.unidad() as uow:
            usuario = await uow.usuarios.por_id(id_usuario)
            if usuario is None or usuario.estado_cuenta is not EstadoCuenta.PENDIENTE_VERIFICACION:
                return 0
            persona = await uow.personas.por_id(usuario.id_persona)
            cedula = self._d.cifrador.descifrar(persona.cedula_cifrada)
            nacimiento = date.fromisoformat(
                self._d.cifrador.descifrar(persona.fecha_nacimiento_cifrada)
            )
            try:
                resultado = await self._identidad.verificar(cedula, nacimiento)
            except ErrorServicioExterno:
                return 0
            persona.fecha_verificacion = self._d.reloj()
            codigo = None
            if resultado.coincide:
                persona.estado_verificacion = "verificada"
                usuario.estado_cuenta = transicionar(
                    usuario.estado_cuenta, EventoCuenta.VERIFICACION_APROBADA
                )
                codigo = await emitir_codigo(uow, self._d, usuario, "127.0.0.1")
            else:
                persona.estado_verificacion = "rechazada"
                usuario.estado_cuenta = transicionar(
                    usuario.estado_cuenta, EventoCuenta.VERIFICACION_RECHAZADA
                )
            await uow.personas.guardar(persona)
            await uow.usuarios.guardar(usuario)
            await self._d.auditoria.publicar(
                EventoAuditoria(
                    "verificacion_identidad",
                    "Verificación de identidad diferida: "
                    + ("confirmada" if resultado.coincide else "rechazada"),
                    "127.0.0.1",
                    usuario.id_usuario,
                    datos_nuevos={"estado_cuenta": usuario.estado_cuenta},
                )
            )
            await uow.confirmar()
        if codigo:
            await enviar_codigo(self._d, usuario, persona.nombres, codigo)
        return 1


class ActivarCuenta:
    """RF-03: activa con el código vigente y acredita el bono una sola vez por cédula (RN-05)."""

    def __init__(self, dependencias: Dependencias) -> None:
        self._d = dependencias

    async def ejecutar(self, correo: str, codigo: str, ip_origen: str) -> ResultadoActivacion:
        ahora = self._d.reloj()
        async with self._d.unidad() as uow:
            usuario = await uow.usuarios.por_correo(correo, bloquear=True)
            vigente = await uow.codigos.vigente_de(usuario.id_usuario) if usuario else None
            if usuario is None or usuario.estado_cuenta is not EstadoCuenta.PENDIENTE_ACTIVACION:
                raise ErrorReglaNegocio(
                    "No hay una activación pendiente para este correo.",
                    codigo="ACTIVACION_NO_PENDIENTE",
                    regla="RN-04",
                )
            if vigente is None:
                raise ErrorReglaNegocio(
                    "No tienes un código vigente. Solicita uno nuevo.",
                    codigo="CODIGO_VENCIDO",
                    regla="RN-04",
                )
            estado = EstadoCodigo(
                vigente.fecha_expiracion, vigente.intentos_codigo, vigente.utilizado
            )
            estado.verificar_disponible(ahora)

            esperado = self._d.cifrador.hash_codigo(usuario.id_usuario, codigo)
            if not hmac.compare_digest(esperado, vigente.codigo_hash):
                restantes = estado.registrar_intento_fallido()
                vigente.intentos_codigo = estado.intentos_codigo
                await uow.codigos.guardar(vigente)
                await self._d.auditoria.publicar(
                    EventoAuditoria(
                        "activacion_fallida",
                        f"Código de activación incorrecto; quedan {restantes} intentos",
                        ip_origen,
                        usuario.id_usuario,
                    )
                )
                await uow.confirmar()
                raise ErrorReglaNegocio(
                    f"El código no es correcto. Te quedan {restantes} intentos.",
                    codigo="CODIGO_INCORRECTO",
                    regla="RN-04",
                )

            vigente.utilizado = True
            await uow.codigos.guardar(vigente)
            usuario.estado_cuenta = transicionar(usuario.estado_cuenta, EventoCuenta.CODIGO_VALIDO)
            await uow.usuarios.guardar(usuario)
            billetera = Billetera(uuid.uuid4(), usuario.id_usuario, 0, 0, ahora)
            persona = await uow.personas.por_id(usuario.id_persona)
            bono = not await uow.transacciones.existe_bono_para_cedula(persona.cedula_hash)
            if bono:
                billetera.saldo_promocional = BONO_ACTIVACION
            await uow.billeteras.agregar(billetera)
            if bono:
                await self._acreditar_bono(uow, billetera, usuario.id_usuario, ip_origen)
            await self._d.auditoria.publicar(
                EventoAuditoria(
                    "activacion_cuenta",
                    "Cuenta activada con código de correo",
                    ip_origen,
                    usuario.id_usuario,
                    datos_anteriores={"estado_cuenta": EstadoCuenta.PENDIENTE_ACTIVACION},
                    datos_nuevos={"estado_cuenta": usuario.estado_cuenta},
                )
            )
            await uow.confirmar()
        return ResultadoActivacion(usuario.id_usuario, billetera.saldo_promocional, bono)

    async def _acreditar_bono(
        self, uow: UnidadDeTrabajo, billetera: Billetera, id_usuario: UUID, ip: str
    ) -> None:
        await uow.transacciones.agregar(
            Transaccion(
                id_transaccion=uuid.uuid4(),
                id_billetera=billetera.id_billetera,
                tipo_transaccion=TipoTransaccion.BONO,
                tipo_ficha=TipoFicha.PROMOCIONAL,
                monto_fichas=BONO_ACTIVACION,
                saldo_resultante=billetera.saldo_promocional,
                fecha_transaccion=billetera.fecha_actualizacion,
            )
        )
        await self._d.auditoria.publicar(
            EventoAuditoria(
                "bono_promocional",
                f"Bono de activación de {BONO_ACTIVACION} fichas promocionales",
                ip,
                id_usuario,
                datos_nuevos={"saldo_promocional": billetera.saldo_promocional},
            )
        )


class ReenviarCodigo:
    """RN-04: se puede pedir un código nuevo. La respuesta no revela si el correo existe."""

    def __init__(self, dependencias: Dependencias) -> None:
        self._d = dependencias

    async def ejecutar(self, correo: str, ip_origen: str) -> None:
        async with self._d.unidad() as uow:
            usuario = await uow.usuarios.por_correo(correo, bloquear=True)
            if usuario is None or usuario.estado_cuenta is not EstadoCuenta.PENDIENTE_ACTIVACION:
                return
            persona = await uow.personas.por_id(usuario.id_persona)
            codigo = await emitir_codigo(uow, self._d, usuario, ip_origen)
            await uow.confirmar()
        await enviar_codigo(self._d, usuario, persona.nombres, codigo)
