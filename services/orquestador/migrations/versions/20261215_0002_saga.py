"""Persiste el progreso de la saga y añade los pagos confirmados en D-02."""

from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from alembic import op

revision = "0002_saga"
down_revision = "0001_juegos"


def upgrade() -> None:
    op.add_column(
        "partida", sa.Column("fase_saga", sa.String(20), server_default="debito", nullable=False)
    )
    op.add_column(
        "partida", sa.Column("ip_origen", sa.String(45), server_default="0.0.0.0", nullable=False)
    )
    op.add_column("partida", sa.Column("saldo_final", sa.JSON(), nullable=True))
    op.add_column("partida", sa.Column("rechazo", sa.JSON(), nullable=True))
    tabla = sa.table(
        "regla_pago",
        sa.column("id_regla_pago", sa.Uuid()),
        sa.column("id_configuracion", sa.Uuid()),
        sa.column("combinacion", sa.String()),
        sa.column("multiplicador", sa.Numeric(6, 2)),
        sa.column("descripcion_regla", sa.String()),
    )
    op.bulk_insert(
        tabla,
        [
            {
                "id_regla_pago": UUID(int=1110),
                "id_configuracion": UUID(int=101),
                "combinacion": "Q-Q-Q",
                "multiplicador": Decimal("2"),
                "descripcion_regla": "Tres Q",
            },
            {
                "id_regla_pago": UUID(int=1111),
                "id_configuracion": UUID(int=101),
                "combinacion": "J-J-J",
                "multiplicador": Decimal("2"),
                "descripcion_regla": "Tres J",
            },
        ],
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM regla_pago WHERE id_regla_pago IN ("
        "'00000000-0000-0000-0000-000000000456', '00000000-0000-0000-0000-000000000457')"
    )
    for columna in ("rechazo", "saldo_final", "ip_origen", "fase_saga"):
        op.drop_column("partida", columna)
