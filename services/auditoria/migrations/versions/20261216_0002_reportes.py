"""Registro de reportes exportados y tipo de evento de revisión."""

import sqlalchemy as sa
from alembic import op

revision = "0002_reportes"
down_revision = "0001_bitacora"


def upgrade() -> None:
    op.create_table(
        "reporte_exportado",
        sa.Column("id_evento", sa.Uuid(), sa.ForeignKey("evento_auditoria.id_evento"), primary_key=True),
        sa.Column("formato", sa.String(3), nullable=False),
        sa.Column("cantidad_eventos", sa.Integer(), nullable=False),
    )
    op.execute("""
        INSERT INTO tipo_evento (id_tipo_evento, nombre_evento, modulo_origen, criticidad)
        VALUES ('97a1cd64-b431-43aa-90f0-40862df70c85', 'observacion_auditoria',
                'ms-auditoria', 'media')
        ON CONFLICT (nombre_evento) DO NOTHING
    """)


def downgrade() -> None:
    op.drop_table("reporte_exportado")
