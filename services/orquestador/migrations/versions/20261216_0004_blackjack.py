"""Habilita blackjack y persiste el estado privado de la mano."""

import sqlalchemy as sa
from alembic import op

revision = "0004_blackjack"
down_revision = "0003_ruleta"


def upgrade() -> None:
    op.add_column("partida", sa.Column("mano_privada", sa.JSON(), nullable=True))
    op.add_column("partida", sa.Column("mano_publica", sa.JSON(), nullable=True))
    op.add_column("partida", sa.Column("revision_mano", sa.Integer(), server_default="0", nullable=False))
    op.add_column("partida", sa.Column("ultima_accion", sa.String(12), nullable=True))
    op.execute("UPDATE juego SET habilitado = true WHERE nombre_juego = 'Blackjack'")


def downgrade() -> None:
    op.execute("UPDATE juego SET habilitado = false WHERE nombre_juego = 'Blackjack'")
    for columna in ("ultima_accion", "revision_mano", "mano_publica", "mano_privada"):
        op.drop_column("partida", columna)
