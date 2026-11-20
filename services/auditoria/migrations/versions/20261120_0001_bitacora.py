"""Bitácora de auditoría: tipo_evento (con semilla) y evento_auditoria de solo inserción.

Revisión: 0001_bitacora
Anterior:
Fecha: 2026-11-20
"""

import uuid
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from app.domain.catalogo import TIPOS_EVENTO

revision: str = "0001_bitacora"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ESPACIO_TIPOS = uuid.UUID("6b1d0c7e-4a0f-4d3e-9b3a-5e2f1c0a7d11")


def upgrade() -> None:
    tipo_evento = op.create_table(
        "tipo_evento",
        sa.Column("id_tipo_evento", sa.Uuid(), primary_key=True),
        sa.Column("nombre_evento", sa.String(50), nullable=False, unique=True),
        sa.Column("modulo_origen", sa.String(30), nullable=False),
        sa.Column("criticidad", sa.String(10), nullable=False),
        sa.CheckConstraint("criticidad IN ('alta', 'media', 'baja')", name="ck_tipo_criticidad"),
    )
    op.create_table(
        "evento_auditoria",
        sa.Column("id_evento", sa.Uuid(), primary_key=True),
        sa.Column("secuencia", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column(
            "id_tipo_evento",
            sa.Uuid(),
            sa.ForeignKey("tipo_evento.id_tipo_evento"),
            nullable=False,
        ),
        sa.Column("id_usuario", sa.Uuid(), nullable=True),
        sa.Column("fecha_evento", sa.DateTime(timezone=True), nullable=False),
        sa.Column("descripcion_evento", sa.String(500), nullable=False),
        sa.Column("datos_anteriores", sa.Text(), nullable=True),
        sa.Column("datos_nuevos", sa.Text(), nullable=True),
        sa.Column("ip_origen", sa.String(45), nullable=False),
        sa.Column("hash_anterior", sa.String(64), nullable=False),
        sa.Column("hash_evento", sa.String(64), nullable=False),
        sa.UniqueConstraint("secuencia", name="uq_evento_secuencia"),
        sa.UniqueConstraint("hash_evento", name="uq_evento_hash"),
        sa.CheckConstraint("char_length(hash_evento) = 64", name="ck_evento_hash"),
    )
    op.create_index("ix_evento_usuario", "evento_auditoria", ["id_usuario"])
    op.create_index("ix_evento_fecha", "evento_auditoria", ["fecha_evento"])

    op.bulk_insert(
        tipo_evento,
        [
            {
                "id_tipo_evento": uuid.uuid5(ESPACIO_TIPOS, tipo.nombre_evento),
                "nombre_evento": tipo.nombre_evento,
                "modulo_origen": tipo.modulo_origen,
                "criticidad": tipo.criticidad,
            }
            for tipo in TIPOS_EVENTO
        ],
    )

    # RN-20 / RNF-05: ningún usuario (ni siquiera el dueño) puede modificar o borrar eventos.
    op.execute(
        """
        CREATE FUNCTION rechazar_modificacion_auditoria() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
          RAISE EXCEPTION 'evento_auditoria es de solo inserción (RN-20): % rechazado', TG_OP
            USING ERRCODE = 'insufficient_privilege';
        END;
        $$;
        """
    )
    op.execute(
        "CREATE TRIGGER tr_evento_solo_insercion BEFORE UPDATE OR DELETE ON evento_auditoria "
        "FOR EACH ROW EXECUTE FUNCTION rechazar_modificacion_auditoria()"
    )
    op.execute(
        "CREATE TRIGGER tr_evento_sin_truncate BEFORE TRUNCATE ON evento_auditoria "
        "FOR EACH STATEMENT EXECUTE FUNCTION rechazar_modificacion_auditoria()"
    )
    # Privilegios explícitos (además de los privilegios por defecto de init.sql).
    op.execute(
        """
        DO $$
        BEGIN
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_auditoria') THEN
            REVOKE UPDATE, DELETE, TRUNCATE ON evento_auditoria FROM app_auditoria;
            REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON tipo_evento FROM app_auditoria;
          END IF;
        END $$;
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS tr_evento_sin_truncate ON evento_auditoria")
    op.execute("DROP TRIGGER IF EXISTS tr_evento_solo_insercion ON evento_auditoria")
    op.execute("DROP FUNCTION IF EXISTS rechazar_modificacion_auditoria()")
    op.drop_table("evento_auditoria")
    op.drop_table("tipo_evento")
