"""Marca de alerta del 80 % para las sesiones de juego."""

import sqlalchemy as sa
from alembic import op

revision = "0005_aviso_sesion"
down_revision = "0004_blackjack"


def upgrade() -> None:
    op.add_column(
        "sesion_juego",
        sa.Column("aviso_tiempo", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("sesion_juego", "aviso_tiempo")
