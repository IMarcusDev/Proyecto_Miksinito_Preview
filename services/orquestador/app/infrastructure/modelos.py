"""Modelos ORM de SQLAlchemy. Los nombres de tablas y columnas siguen el DER (snake_case)."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarativa de los modelos del servicio."""
