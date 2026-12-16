"""Modelos ORM de bd_auditoria (tablas de ms-auditoria). Nombres según el DER."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, String, Text, Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarativa de los modelos del servicio."""


class TipoEventoModelo(Base):
    __tablename__ = "tipo_evento"

    id_tipo_evento: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    nombre_evento: Mapped[str] = mapped_column(String(50), unique=True)
    modulo_origen: Mapped[str] = mapped_column(String(30))
    criticidad: Mapped[str] = mapped_column(String(10))


class EventoAuditoriaModelo(Base):
    """Registro de solo inserción. ``secuencia`` es técnica: fija el orden de la cadena."""

    __tablename__ = "evento_auditoria"

    id_evento: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    secuencia: Mapped[int] = mapped_column(BigInteger, Identity(always=True), unique=True)
    id_tipo_evento: Mapped[UUID] = mapped_column(ForeignKey("tipo_evento.id_tipo_evento"))
    id_usuario: Mapped[UUID | None] = mapped_column(Uuid, index=True)
    fecha_evento: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    descripcion_evento: Mapped[str] = mapped_column(String(500))
    datos_anteriores: Mapped[str | None] = mapped_column(Text)
    datos_nuevos: Mapped[str | None] = mapped_column(Text)
    ip_origen: Mapped[str] = mapped_column(String(45))
    hash_anterior: Mapped[str] = mapped_column(String(64))
    hash_evento: Mapped[str] = mapped_column(String(64), unique=True)
