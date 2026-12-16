"""Puertos (interfaces) y registros de la capa de aplicación de ms-usuarios.

La infraestructura implementa estos protocolos (SQLAlchemy, httpx, SMTP, Fernet, bcrypt,
PyJWT, pyotp); las pruebas unitarias usan dobles en memoria.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from types import TracebackType
from typing import Any, Literal, Protocol, Self
from uuid import UUID

from app.application.seguridad import Rol
from app.domain.billetera import TipoFicha, TipoTransaccion
from app.domain.cuenta import EstadoCuenta

Reloj = Callable[[], datetime]


# ------------------------------------------------------------------ registros
@dataclass
class Persona:
    id_persona: UUID
    cedula_cifrada: str
    cedula_hash: str
    cedula_ultimos4: str
    nombres: str
    apellidos: str
    fecha_nacimiento_cifrada: str
    estado_verificacion: Literal["pendiente", "verificada", "rechazada"]
    fecha_verificacion: datetime | None = None


@dataclass
class Usuario:
    id_usuario: UUID
    id_persona: UUID
    correo: str
    nombre_usuario: str
    contrasena_hash: str
    estado_cuenta: EstadoCuenta
    rol: Rol
    segundo_factor: bool
    consentimiento_datos: bool
    fecha_registro: datetime
    intentos_fallidos: int = 0
    ultimo_acceso: datetime | None = None
    bloqueo_hasta: datetime | None = None
    totp_secreto_cifrado: str | None = None


@dataclass
class CodigoActivacion:
    id_codigo: UUID
    id_usuario: UUID
    codigo_hash: str
    fecha_emision: datetime
    fecha_expiracion: datetime
    intentos_codigo: int = 0
    utilizado: bool = False


@dataclass
class Billetera:
    id_billetera: UUID
    id_usuario: UUID
    saldo_regular: int
    saldo_promocional: int
    fecha_actualizacion: datetime


@dataclass(frozen=True)
class Paquete:
    id_paquete: UUID
    cantidad_fichas: int
    precio_simulado: Decimal
    paquete_activo: bool


@dataclass(frozen=True)
class Transaccion:
    id_transaccion: UUID
    id_billetera: UUID
    tipo_transaccion: TipoTransaccion
    tipo_ficha: TipoFicha
    monto_fichas: int
    saldo_resultante: int
    fecha_transaccion: datetime
    valor_simulado: Decimal | None = None
    id_paquete: UUID | None = None
    id_partida: UUID | None = None


@dataclass(frozen=True)
class EventoAuditoria:
    """Cuerpo de registrarEvento (contracts/auditoria/registrar_evento.schema.json)."""

    tipo_evento: str
    descripcion_evento: str
    ip_origen: str
    id_usuario: UUID | None = None
    datos_anteriores: Mapping[str, Any] | None = None
    datos_nuevos: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class ResultadoIdentidad:
    coincide: bool
    motivo: str | None = None


@dataclass(frozen=True)
class TokenEmitido:
    token: str
    expira: datetime


@dataclass
class PaginaMovimientos:
    total: int
    movimientos: list[Transaccion] = field(default_factory=list)


# ------------------------------------------------------------------ repositorios
class RepositorioPersonas(Protocol):
    async def existe_cedula(self, cedula_hash: str) -> bool: ...
    async def agregar(self, persona: Persona) -> None: ...
    async def por_id(self, id_persona: UUID) -> Persona: ...
    async def guardar(self, persona: Persona) -> None: ...


class RepositorioUsuarios(Protocol):
    async def existe_correo(self, correo: str) -> bool: ...
    async def existe_nombre_usuario(self, nombre_usuario: str) -> bool: ...
    async def por_correo(self, correo: str, *, bloquear: bool = False) -> Usuario | None: ...
    async def por_id(self, id_usuario: UUID) -> Usuario | None: ...
    async def estado_para_jugar(
        self, id_usuario: UUID, ahora: datetime
    ) -> tuple[EstadoCuenta | None, bool]: ...
    async def agregar(self, usuario: Usuario) -> None: ...
    async def guardar(self, usuario: Usuario) -> None: ...
    async def pendientes_de_verificacion(self, limite: int) -> list[Usuario]: ...


class RepositorioCodigos(Protocol):
    async def agregar(self, codigo: CodigoActivacion) -> None: ...
    async def vigente_de(self, id_usuario: UUID) -> CodigoActivacion | None: ...
    async def guardar(self, codigo: CodigoActivacion) -> None: ...
    async def invalidar_de(self, id_usuario: UUID) -> None: ...


class RepositorioBilleteras(Protocol):
    async def agregar(self, billetera: Billetera) -> None: ...
    async def de_usuario(self, id_usuario: UUID, *, bloquear: bool = False) -> Billetera | None: ...
    async def guardar(self, billetera: Billetera) -> None: ...


class RepositorioPaquetes(Protocol):
    async def activos(self) -> list[Paquete]: ...
    async def por_id(self, id_paquete: UUID) -> Paquete | None: ...


class RepositorioTransacciones(Protocol):
    async def agregar(self, transaccion: Transaccion) -> None: ...
    async def por_id(self, id_transaccion: UUID) -> Transaccion | None: ...

    async def de_partida(self, id_partida: UUID) -> list[Transaccion]: ...

    async def sumar_apuestas_regulares_desde(self, id_billetera: UUID, desde: datetime) -> int: ...
    async def contar_compras_desde(self, id_billetera: UUID, desde: datetime) -> int: ...
    async def existe_bono_para_cedula(self, cedula_hash: str) -> bool: ...
    async def historial(
        self, id_billetera: UUID, desplazamiento: int, limite: int
    ) -> PaginaMovimientos: ...


@dataclass(frozen=True)
class LimiteResponsable:
    tipo: str
    minimo: int
    maximo: int
    vigente: int
    pendiente: int | None = None
    desde: datetime | None = None


class RepositorioLimites(Protocol):
    async def limite_con_alertas(
        self, id_usuario: UUID, tipo: str, ahora: datetime
    ) -> tuple[UUID, int]: ...

    async def registrar_alerta(
        self, id_limite: UUID, porcentaje: int, accion: str, ahora: datetime
    ) -> None: ...

    async def limite_compras_diarias(self, id_usuario: UUID, ahora: datetime) -> int: ...
    async def en_pausa(self, id_usuario: UUID, ahora: datetime) -> bool: ...
    async def pausa_hasta(self, id_usuario: UUID, ahora: datetime) -> datetime | None: ...
    async def iniciar_pausa(
        self, id_usuario: UUID, duracion: str, inicio: datetime, fin: datetime
    ) -> None: ...
    async def consultar(
        self, id_usuario: UUID, tipo: str, ahora: datetime
    ) -> LimiteResponsable: ...
    async def cambiar(
        self, id_usuario: UUID, limite: LimiteResponsable, ahora: datetime
    ) -> None: ...


class UnidadDeTrabajo(Protocol):
    """Transacción atómica por caso de uso: todo se confirma o nada (RF-11)."""

    personas: RepositorioPersonas
    usuarios: RepositorioUsuarios
    codigos: RepositorioCodigos
    billeteras: RepositorioBilleteras
    paquetes: RepositorioPaquetes
    transacciones: RepositorioTransacciones
    limites: RepositorioLimites

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        tipo: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None: ...

    async def confirmar(self) -> None: ...


FabricaUnidadDeTrabajo = Callable[[], UnidadDeTrabajo]


# ------------------------------------------------------------------ servicios
class ServicioIdentidad(Protocol):
    """IVerificacionIdentidad. Lanza ErrorServicioExterno si no responde a tiempo."""

    async def verificar(self, cedula: str, fecha_nacimiento: date) -> ResultadoIdentidad: ...


class ServicioCorreo(Protocol):
    """ICorreo."""

    async def enviar_codigo(self, correo: str, nombre: str, codigo: str) -> None: ...


class PublicadorAuditoria(Protocol):
    """IAuditoria.registrarEvento. Lanza ErrorServicioExterno si falla (RF-14)."""

    async def publicar(self, evento: EventoAuditoria) -> None: ...


class Cifrador(Protocol):
    def cifrar(self, texto: str) -> str: ...
    def descifrar(self, cifrado: str) -> str: ...
    def hash_cedula(self, cedula: str) -> str: ...
    def hash_codigo(self, id_usuario: UUID, codigo: str) -> str: ...


class HasherContrasenas(Protocol):
    async def generar(self, contrasena: str) -> str: ...
    async def verificar(self, contrasena: str, hash_guardado: str) -> bool: ...


class EmisorTokens(Protocol):
    def emitir(self, id_usuario: UUID, rol: Rol, ahora: datetime) -> TokenEmitido: ...


class SegundoFactor(Protocol):
    def nuevo_secreto(self) -> str: ...
    def uri(self, secreto: str, correo: str) -> str: ...
    def verificar(self, secreto: str, codigo: str, ahora: datetime) -> bool: ...
