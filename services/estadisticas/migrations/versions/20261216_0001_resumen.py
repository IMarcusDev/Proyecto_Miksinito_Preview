"""Persistencia de los resúmenes estadísticos por período."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001_resumen"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "resumen_estadistico",
        sa.Column("dias", sa.SmallInteger(), primary_key=True),
        sa.Column("fecha_corte", sa.Date(), primary_key=True),
        sa.Column("calculado_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("datos", JSONB(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("resumen_estadistico")
