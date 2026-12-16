"""Habilita la ruleta en el catálogo."""

from alembic import op

revision = "0003_ruleta"
down_revision = "0002_saga"


def upgrade() -> None:
    op.execute("UPDATE juego SET habilitado = true WHERE nombre_juego = 'Ruleta europea'")


def downgrade() -> None:
    op.execute("UPDATE juego SET habilitado = false WHERE nombre_juego = 'Ruleta europea'")
