"""Modelos ORM de SQLAlchemy. Los nombres de tablas y columnas siguen el DER (snake_case)."""

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarativa de los modelos del servicio."""


class Juego(Base):
    __tablename__ = "juego"

    id_juego: Mapped[UUID] = mapped_column(primary_key=True)
    nombre_juego: Mapped[str] = mapped_column(String(40), unique=True)
    tipo_juego: Mapped[str] = mapped_column(String(20))
    ruta_servicio: Mapped[str] = mapped_column(String(200))
    habilitado: Mapped[bool]


class ConfiguracionJuego(Base):
    __tablename__ = "configuracion_juego"
    __table_args__ = (
        CheckConstraint("apuesta_minima > 0", name="ck_configuracion_apuesta_minima"),
        CheckConstraint("apuesta_maxima >= apuesta_minima", name="ck_configuracion_apuesta_maxima"),
        UniqueConstraint("id_juego", "version_config", name="uq_configuracion_version"),
        Index(
            "uq_configuracion_vigente", "id_juego", unique=True, postgresql_where=text("vigente")
        ),
    )

    id_configuracion: Mapped[UUID] = mapped_column(primary_key=True)
    id_juego: Mapped[UUID] = mapped_column(ForeignKey("juego.id_juego"))
    apuesta_minima: Mapped[int]
    apuesta_maxima: Mapped[int]
    version_config: Mapped[int] = mapped_column(SmallInteger)
    fecha_vigencia: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    vigente: Mapped[bool]


class ReglaPago(Base):
    __tablename__ = "regla_pago"
    __table_args__ = (
        CheckConstraint("multiplicador > 0", name="ck_regla_pago_multiplicador"),
        UniqueConstraint("id_configuracion", "combinacion", name="uq_regla_pago_combinacion"),
    )

    id_regla_pago: Mapped[UUID] = mapped_column(primary_key=True)
    id_configuracion: Mapped[UUID] = mapped_column(
        ForeignKey("configuracion_juego.id_configuracion")
    )
    combinacion: Mapped[str] = mapped_column(String(50))
    multiplicador: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    descripcion_regla: Mapped[str | None] = mapped_column(String(200))


class SesionJuego(Base):
    __tablename__ = "sesion_juego"
    __table_args__ = (
        CheckConstraint("minutos_jugados >= 0", name="ck_sesion_minutos"),
        CheckConstraint(
            "(estado_sesion = 'abierta' AND fecha_fin IS NULL) OR "
            "(estado_sesion IN ('cerrada_jugador', 'cerrada_limite') AND fecha_fin IS NOT NULL)",
            name="ck_sesion_estado",
        ),
        Index(
            "uq_sesion_abierta",
            "id_usuario",
            unique=True,
            postgresql_where=text("estado_sesion = 'abierta'"),
        ),
    )

    id_sesion: Mapped[UUID] = mapped_column(primary_key=True)
    id_usuario: Mapped[UUID] = mapped_column(index=True)
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    minutos_jugados: Mapped[int] = mapped_column(SmallInteger)
    estado_sesion: Mapped[str] = mapped_column(String(20))
    aviso_tiempo: Mapped[bool] = mapped_column(server_default=text("false"))


class Partida(Base):
    __tablename__ = "partida"
    __table_args__ = (
        CheckConstraint("monto_apostado > 0", name="ck_partida_monto"),
        CheckConstraint("monto_premio >= 0", name="ck_partida_premio"),
        CheckConstraint(
            "(estado_partida = 'en_curso' AND fecha_cierre IS NULL) OR "
            "(estado_partida IN ('cerrada', 'anulada') AND fecha_cierre IS NOT NULL)",
            name="ck_partida_estado",
        ),
    )

    id_partida: Mapped[UUID] = mapped_column(primary_key=True)
    id_sesion: Mapped[UUID] = mapped_column(ForeignKey("sesion_juego.id_sesion"), index=True)
    id_configuracion: Mapped[UUID] = mapped_column(
        ForeignKey("configuracion_juego.id_configuracion")
    )
    estado_partida: Mapped[str] = mapped_column(String(20))
    resultado: Mapped[str | None] = mapped_column(String(200))
    monto_apostado: Mapped[int]
    monto_premio: Mapped[int] = mapped_column(server_default=text("0"))
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fecha_cierre: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    fase_saga: Mapped[str] = mapped_column(String(20), server_default="debito")
    # Valor almacenado cuando el origen de la partida no está disponible.
    ip_origen: Mapped[str] = mapped_column(
        String(45),
        server_default="0.0.0.0",  # noqa: S104  # nosec B104
    )
    saldo_final: Mapped[dict[str, int] | None] = mapped_column(JSON)
    rechazo: Mapped[dict[str, str | None] | None] = mapped_column(JSON)
    mano_privada: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    mano_publica: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    revision_mano: Mapped[int] = mapped_column(server_default=text("0"))
    ultima_accion: Mapped[str | None] = mapped_column(String(12))


class Apuesta(Base):
    __tablename__ = "apuesta"
    __table_args__ = (
        CheckConstraint("monto_apuesta > 0", name="ck_apuesta_monto"),
        CheckConstraint("monto_pago >= 0", name="ck_apuesta_pago"),
    )

    id_apuesta: Mapped[UUID] = mapped_column(primary_key=True)
    id_partida: Mapped[UUID] = mapped_column(ForeignKey("partida.id_partida"), index=True)
    tipo_apuesta: Mapped[str] = mapped_column(String(30))
    seleccion: Mapped[str] = mapped_column(String(50))
    monto_apuesta: Mapped[int]
    monto_pago: Mapped[int] = mapped_column(server_default=text("0"))
