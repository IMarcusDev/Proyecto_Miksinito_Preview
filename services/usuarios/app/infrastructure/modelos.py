"""Modelos ORM de bd_usuarios. Nombres del DER; cambios de D-01 documentados en ADR-006."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

FechaHora = DateTime(timezone=True)


class Base(DeclarativeBase):
    """Base declarativa de los modelos del servicio."""


class PersonaModelo(Base):
    __tablename__ = "persona"

    id_persona: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    cedula_cifrada: Mapped[str] = mapped_column(Text)
    cedula_hash: Mapped[str] = mapped_column(String(64), unique=True)
    cedula_ultimos4: Mapped[str] = mapped_column(String(4))
    nombres: Mapped[str] = mapped_column(String(60))
    apellidos: Mapped[str] = mapped_column(String(60))
    fecha_nacimiento_cifrada: Mapped[str] = mapped_column(Text)
    estado_verificacion: Mapped[str] = mapped_column(String(20))
    fecha_verificacion: Mapped[datetime | None] = mapped_column(FechaHora)


class UsuarioModelo(Base):
    __tablename__ = "usuario"

    id_usuario: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_persona: Mapped[UUID] = mapped_column(ForeignKey("persona.id_persona"), unique=True)
    correo: Mapped[str] = mapped_column(String(100), unique=True)
    nombre_usuario: Mapped[str] = mapped_column(String(40), unique=True)
    contrasena_hash: Mapped[str] = mapped_column(String(255))
    estado_cuenta: Mapped[str] = mapped_column(String(25))
    intentos_fallidos: Mapped[int] = mapped_column(SmallInteger, default=0)
    segundo_factor: Mapped[bool] = mapped_column(Boolean)
    consentimiento_datos: Mapped[bool] = mapped_column(Boolean)
    fecha_registro: Mapped[datetime] = mapped_column(FechaHora)
    ultimo_acceso: Mapped[datetime | None] = mapped_column(FechaHora)
    bloqueo_hasta: Mapped[datetime | None] = mapped_column(FechaHora)
    sesiones_revocadas_desde: Mapped[datetime | None] = mapped_column(FechaHora)
    totp_secreto_cifrado: Mapped[str | None] = mapped_column(Text)


class RolModelo(Base):
    __tablename__ = "rol"

    id_rol: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    nombre_rol: Mapped[str] = mapped_column(String(30), unique=True)
    descripcion_rol: Mapped[str | None] = mapped_column(String(200))


class UsuarioRolModelo(Base):
    __tablename__ = "usuario_rol"
    __table_args__ = (UniqueConstraint("id_usuario", "id_rol", name="uq_usuario_rol"),)

    id_usuario_rol: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_usuario: Mapped[UUID] = mapped_column(ForeignKey("usuario.id_usuario"))
    id_rol: Mapped[UUID] = mapped_column(ForeignKey("rol.id_rol"))
    fecha_asignacion: Mapped[datetime] = mapped_column(FechaHora)
    estado_asignacion: Mapped[str] = mapped_column(String(20))


class CodigoActivacionModelo(Base):
    __tablename__ = "codigo_activacion"

    id_codigo: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_usuario: Mapped[UUID] = mapped_column(ForeignKey("usuario.id_usuario"), index=True)
    codigo_hash: Mapped[str] = mapped_column(String(255))
    fecha_emision: Mapped[datetime] = mapped_column(FechaHora)
    fecha_expiracion: Mapped[datetime] = mapped_column(FechaHora)
    intentos_codigo: Mapped[int] = mapped_column(SmallInteger, default=0)
    utilizado: Mapped[bool] = mapped_column(Boolean, default=False)


class BilleteraModelo(Base):
    __tablename__ = "billetera"
    __table_args__ = (
        CheckConstraint("saldo_regular >= 0", name="ck_billetera_regular"),
        CheckConstraint("saldo_promocional >= 0", name="ck_billetera_promocional"),
    )

    id_billetera: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_usuario: Mapped[UUID] = mapped_column(ForeignKey("usuario.id_usuario"), unique=True)
    saldo_regular: Mapped[int] = mapped_column(Integer)
    saldo_promocional: Mapped[int] = mapped_column(Integer)
    fecha_actualizacion: Mapped[datetime] = mapped_column(FechaHora)


class PaqueteFichasModelo(Base):
    __tablename__ = "paquete_fichas"

    id_paquete: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    cantidad_fichas: Mapped[int] = mapped_column(Integer, unique=True)
    precio_simulado: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    paquete_activo: Mapped[bool] = mapped_column(Boolean)


class TransaccionModelo(Base):
    __tablename__ = "transaccion"

    id_transaccion: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_billetera: Mapped[UUID] = mapped_column(ForeignKey("billetera.id_billetera"), index=True)
    id_paquete: Mapped[UUID | None] = mapped_column(ForeignKey("paquete_fichas.id_paquete"))
    id_partida: Mapped[UUID | None] = mapped_column(Uuid)
    tipo_transaccion: Mapped[str] = mapped_column(String(20))
    tipo_ficha: Mapped[str] = mapped_column(String(15))
    monto_fichas: Mapped[int] = mapped_column(Integer)
    valor_simulado: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    saldo_resultante: Mapped[int] = mapped_column(Integer)
    fecha_transaccion: Mapped[datetime] = mapped_column(FechaHora, index=True)


class ParametroLimiteModelo(Base):
    __tablename__ = "parametro_limite"

    id_parametro: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    tipo_limite: Mapped[str] = mapped_column(String(30), unique=True)
    unidad: Mapped[str] = mapped_column(String(15))
    valor_minimo: Mapped[int] = mapped_column(Integer)
    valor_maximo: Mapped[int] = mapped_column(Integer)
    valor_defecto: Mapped[int] = mapped_column(Integer)


class LimiteJuegoModelo(Base):
    __tablename__ = "limite_juego"
    __table_args__ = (UniqueConstraint("id_usuario", "id_parametro", name="uq_limite_usuario"),)

    id_limite: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_usuario: Mapped[UUID] = mapped_column(ForeignKey("usuario.id_usuario"))
    id_parametro: Mapped[UUID] = mapped_column(ForeignKey("parametro_limite.id_parametro"))
    valor_limite: Mapped[int] = mapped_column(Integer)
    valor_pendiente: Mapped[int | None] = mapped_column(Integer)
    fecha_vigencia_cambio: Mapped[datetime | None] = mapped_column(FechaHora)
    fecha_actualizacion: Mapped[datetime] = mapped_column(FechaHora)


class AlertaLimiteModelo(Base):
    __tablename__ = "alerta_limite"

    id_alerta: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_limite: Mapped[UUID] = mapped_column(ForeignKey("limite_juego.id_limite"))
    porcentaje_consumo: Mapped[int] = mapped_column(SmallInteger)
    accion_aplicada: Mapped[str] = mapped_column(String(20))
    fecha_alerta: Mapped[datetime] = mapped_column(FechaHora)


class PausaJuegoModelo(Base):
    __tablename__ = "pausa_juego"

    id_pausa: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    id_usuario: Mapped[UUID] = mapped_column(ForeignKey("usuario.id_usuario"), index=True)
    duracion: Mapped[str] = mapped_column(String(10))
    fecha_inicio: Mapped[datetime] = mapped_column(FechaHora)
    fecha_fin: Mapped[datetime] = mapped_column(FechaHora)
