"""Registra cuándo se revocaron los tokens de un jugador."""

import sqlalchemy as sa
from alembic import op

revision = "0004_revocacion"
down_revision = "0003_idempotencia_partida"


def upgrade() -> None:
    op.add_column("usuario", sa.Column("sesiones_revocadas_desde", sa.DateTime(timezone=True)))


def downgrade() -> None:
    op.drop_column("usuario", "sesiones_revocadas_desde")
