"""Crea el catalogo, las sesiones y el historial de juego (HU-06)."""

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from alembic import op

revision = "0001_juegos"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "juego",
        sa.Column("id_juego", sa.Uuid(), nullable=False),
        sa.Column("nombre_juego", sa.String(length=40), nullable=False),
        sa.Column("tipo_juego", sa.String(length=20), nullable=False),
        sa.Column("ruta_servicio", sa.String(length=200), nullable=False),
        sa.Column("habilitado", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id_juego"),
        sa.UniqueConstraint("nombre_juego"),
    )
    op.create_table(
        "sesion_juego",
        sa.Column("id_sesion", sa.Uuid(), nullable=False),
        sa.Column("id_usuario", sa.Uuid(), nullable=False),
        sa.Column("fecha_inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fecha_fin", sa.DateTime(timezone=True), nullable=True),
        sa.Column("minutos_jugados", sa.SmallInteger(), nullable=False),
        sa.Column("estado_sesion", sa.String(length=20), nullable=False),
        sa.CheckConstraint(
            "(estado_sesion = 'abierta' AND fecha_fin IS NULL) OR (estado_sesion IN ('cerrada_jugador', 'cerrada_limite') AND fecha_fin IS NOT NULL)",
            name="ck_sesion_estado",
        ),
        sa.CheckConstraint("minutos_jugados >= 0", name="ck_sesion_minutos"),
        sa.PrimaryKeyConstraint("id_sesion"),
    )
    op.create_index(
        op.f("ix_sesion_juego_id_usuario"), "sesion_juego", ["id_usuario"], unique=False
    )
    op.create_index(
        "uq_sesion_abierta",
        "sesion_juego",
        ["id_usuario"],
        unique=True,
        postgresql_where=sa.text("estado_sesion = 'abierta'"),
    )
    op.create_table(
        "configuracion_juego",
        sa.Column("id_configuracion", sa.Uuid(), nullable=False),
        sa.Column("id_juego", sa.Uuid(), nullable=False),
        sa.Column("apuesta_minima", sa.Integer(), nullable=False),
        sa.Column("apuesta_maxima", sa.Integer(), nullable=False),
        sa.Column("version_config", sa.SmallInteger(), nullable=False),
        sa.Column("fecha_vigencia", sa.DateTime(timezone=True), nullable=False),
        sa.Column("vigente", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "apuesta_maxima >= apuesta_minima", name="ck_configuracion_apuesta_maxima"
        ),
        sa.CheckConstraint("apuesta_minima > 0", name="ck_configuracion_apuesta_minima"),
        sa.ForeignKeyConstraint(["id_juego"], ["juego.id_juego"]),
        sa.PrimaryKeyConstraint("id_configuracion"),
        sa.UniqueConstraint("id_juego", "version_config", name="uq_configuracion_version"),
    )
    op.create_index(
        "uq_configuracion_vigente",
        "configuracion_juego",
        ["id_juego"],
        unique=True,
        postgresql_where=sa.text("vigente"),
    )
    op.create_table(
        "partida",
        sa.Column("id_partida", sa.Uuid(), nullable=False),
        sa.Column("id_sesion", sa.Uuid(), nullable=False),
        sa.Column("id_configuracion", sa.Uuid(), nullable=False),
        sa.Column("estado_partida", sa.String(length=20), nullable=False),
        sa.Column("resultado", sa.String(length=200), nullable=True),
        sa.Column("monto_apostado", sa.Integer(), nullable=False),
        sa.Column("monto_premio", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("fecha_inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fecha_cierre", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "(estado_partida = 'en_curso' AND fecha_cierre IS NULL) OR (estado_partida IN ('cerrada', 'anulada') AND fecha_cierre IS NOT NULL)",
            name="ck_partida_estado",
        ),
        sa.CheckConstraint("monto_apostado > 0", name="ck_partida_monto"),
        sa.CheckConstraint("monto_premio >= 0", name="ck_partida_premio"),
        sa.ForeignKeyConstraint(["id_configuracion"], ["configuracion_juego.id_configuracion"]),
        sa.ForeignKeyConstraint(["id_sesion"], ["sesion_juego.id_sesion"]),
        sa.PrimaryKeyConstraint("id_partida"),
    )
    op.create_index(op.f("ix_partida_id_sesion"), "partida", ["id_sesion"], unique=False)
    op.create_table(
        "regla_pago",
        sa.Column("id_regla_pago", sa.Uuid(), nullable=False),
        sa.Column("id_configuracion", sa.Uuid(), nullable=False),
        sa.Column("combinacion", sa.String(length=50), nullable=False),
        sa.Column("multiplicador", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("descripcion_regla", sa.String(length=200), nullable=True),
        sa.CheckConstraint("multiplicador > 0", name="ck_regla_pago_multiplicador"),
        sa.ForeignKeyConstraint(["id_configuracion"], ["configuracion_juego.id_configuracion"]),
        sa.PrimaryKeyConstraint("id_regla_pago"),
        sa.UniqueConstraint("id_configuracion", "combinacion", name="uq_regla_pago_combinacion"),
    )
    op.create_table(
        "apuesta",
        sa.Column("id_apuesta", sa.Uuid(), nullable=False),
        sa.Column("id_partida", sa.Uuid(), nullable=False),
        sa.Column("tipo_apuesta", sa.String(length=30), nullable=False),
        sa.Column("seleccion", sa.String(length=50), nullable=False),
        sa.Column("monto_apuesta", sa.Integer(), nullable=False),
        sa.Column("monto_pago", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.CheckConstraint("monto_apuesta > 0", name="ck_apuesta_monto"),
        sa.CheckConstraint("monto_pago >= 0", name="ck_apuesta_pago"),
        sa.ForeignKeyConstraint(["id_partida"], ["partida.id_partida"]),
        sa.PrimaryKeyConstraint("id_apuesta"),
    )
    op.create_index(op.f("ix_apuesta_id_partida"), "apuesta", ["id_partida"], unique=False)

    sembrar_catalogo()


def sembrar_catalogo() -> None:
    juego = sa.table(
        "juego",
        sa.column("id_juego", sa.Uuid()),
        sa.column("nombre_juego", sa.String()),
        sa.column("tipo_juego", sa.String()),
        sa.column("ruta_servicio", sa.String()),
        sa.column("habilitado", sa.Boolean()),
    )
    configuracion = sa.table(
        "configuracion_juego",
        sa.column("id_configuracion", sa.Uuid()),
        sa.column("id_juego", sa.Uuid()),
        sa.column("apuesta_minima", sa.Integer()),
        sa.column("apuesta_maxima", sa.Integer()),
        sa.column("version_config", sa.SmallInteger()),
        sa.column("fecha_vigencia", sa.DateTime(timezone=True)),
        sa.column("vigente", sa.Boolean()),
    )
    regla = sa.table(
        "regla_pago",
        sa.column("id_regla_pago", sa.Uuid()),
        sa.column("id_configuracion", sa.Uuid()),
        sa.column("combinacion", sa.String()),
        sa.column("multiplicador", sa.Numeric(6, 2)),
        sa.column("descripcion_regla", sa.String()),
    )
    datos = (
        (
            "Tragamonedas",
            "maquina",
            "http://ms-tragamonedas:8003",
            True,
            10,
            500,
            (
                ("7-7-7", "50", "Tres 7"),
                ("BAR-BAR-BAR", "20", "Tres BAR"),
                ("A-A-A", "10", "Tres A"),
                ("K-K-K", "10", "Tres K"),
                ("par", "2", "Dos simbolos iguales"),
            ),
        ),
        (
            "Ruleta europea",
            "mesa",
            "http://ms-ruleta:8004",
            False,
            20,
            1000,
            (
                ("pleno", "36", "Pleno"),
                ("docena", "3", "Docena"),
                ("columna", "3", "Columna"),
                ("rojo_negro", "2", "Rojo o negro"),
                ("par_impar", "2", "Par o impar"),
                ("mitad", "2", "1-18 o 19-36"),
            ),
        ),
        (
            "Blackjack",
            "cartas",
            "http://ms-blackjack:8005",
            False,
            25,
            800,
            (
                ("ganadora", "2", "Mano ganadora"),
                ("natural", "2.50", "Blackjack natural"),
                ("empate", "1", "Devolucion de la apuesta"),
            ),
        ),
    )
    for numero, (nombre, tipo, ruta, habilitado, minimo, maximo, pagos) in enumerate(datos, 1):
        id_juego = UUID(int=numero)
        id_configuracion = UUID(int=100 + numero)
        op.bulk_insert(
            juego,
            [
                {
                    "id_juego": id_juego,
                    "nombre_juego": nombre,
                    "tipo_juego": tipo,
                    "ruta_servicio": ruta,
                    "habilitado": habilitado,
                }
            ],
        )
        op.bulk_insert(
            configuracion,
            [
                {
                    "id_configuracion": id_configuracion,
                    "id_juego": id_juego,
                    "apuesta_minima": minimo,
                    "apuesta_maxima": maximo,
                    "version_config": 1,
                    "fecha_vigencia": datetime(2026, 1, 1, tzinfo=UTC),
                    "vigente": True,
                }
            ],
        )
        op.bulk_insert(
            regla,
            [
                {
                    "id_regla_pago": UUID(int=1000 + numero * 100 + fila),
                    "id_configuracion": id_configuracion,
                    "combinacion": combinacion,
                    "multiplicador": Decimal(multiplicador),
                    "descripcion_regla": descripcion,
                }
                for fila, (combinacion, multiplicador, descripcion) in enumerate(pagos, 1)
            ],
        )


def downgrade() -> None:
    op.drop_index(op.f("ix_apuesta_id_partida"), table_name="apuesta")
    op.drop_table("apuesta")
    op.drop_table("regla_pago")
    op.drop_index(op.f("ix_partida_id_sesion"), table_name="partida")
    op.drop_table("partida")
    op.drop_index(
        "uq_configuracion_vigente",
        table_name="configuracion_juego",
        postgresql_where=sa.text("vigente"),
    )
    op.drop_table("configuracion_juego")
    op.drop_index(
        "uq_sesion_abierta",
        table_name="sesion_juego",
        postgresql_where=sa.text("estado_sesion = 'abierta'"),
    )
    op.drop_index(op.f("ix_sesion_juego_id_usuario"), table_name="sesion_juego")
    op.drop_table("sesion_juego")
    op.drop_table("juego")
