"""Una fila por partida, tipo de movimiento y tipo de ficha."""

import sqlalchemy as sa
from alembic import op

revision = "0003_idempotencia_partida"
down_revision = "0002_cuentas_de_prueba"


def upgrade() -> None:
    op.create_index(
        "uq_transaccion_partida_tipo_ficha",
        "transaccion",
        ["id_partida", "tipo_transaccion", "tipo_ficha"],
        unique=True,
        postgresql_where=sa.text("id_partida IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_transaccion_partida_tipo_ficha", table_name="transaccion")
