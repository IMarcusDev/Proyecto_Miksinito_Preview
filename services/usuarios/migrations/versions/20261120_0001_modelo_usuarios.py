"""bd_usuarios: las 12 tablas del DER con restricciones y datos semilla.

Revisión: 0001_modelo_usuarios
Anterior:
Fecha: 2026-11-20
"""

import uuid
from collections.abc import Sequence
from decimal import Decimal

import sqlalchemy as sa
from alembic import op

revision: str = "0001_modelo_usuarios"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ESPACIO = uuid.UUID("8f2a1c4e-2b7d-4c1e-9a6f-3d5b7e9c1a20")
FECHA = sa.DateTime(timezone=True)
ESTADOS_CUENTA = (
    "pendiente_verificacion",
    "pendiente_activacion",
    "activa",
    "bloqueada",
    "pausada",
    "suspendida",
    "rechazada",
)
TIPOS_TRANSACCION = ("compra", "canje", "bono", "apuesta", "premio", "devolucion")


def _en(columna: str, valores: Sequence[str]) -> str:
    return f"{columna} IN ({', '.join(repr(v) for v in valores)})"


def upgrade() -> None:
    op.create_table(
        "persona",
        sa.Column("id_persona", sa.Uuid(), primary_key=True),
        sa.Column("cedula_cifrada", sa.Text(), nullable=False),
        sa.Column("cedula_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("cedula_ultimos4", sa.String(4), nullable=False),
        sa.Column("nombres", sa.String(60), nullable=False),
        sa.Column("apellidos", sa.String(60), nullable=False),
        sa.Column("fecha_nacimiento_cifrada", sa.Text(), nullable=False),
        sa.Column("estado_verificacion", sa.String(20), nullable=False),
        sa.Column("fecha_verificacion", FECHA, nullable=True),
        sa.CheckConstraint(
            _en("estado_verificacion", ("pendiente", "verificada", "rechazada")),
            name="ck_persona_verificacion",
        ),
        sa.CheckConstraint("cedula_ultimos4 ~ '^[0-9]{4}$'", name="ck_persona_ultimos4"),
    )
    op.create_table(
        "usuario",
        sa.Column("id_usuario", sa.Uuid(), primary_key=True),
        sa.Column(
            "id_persona",
            sa.Uuid(),
            sa.ForeignKey("persona.id_persona"),
            nullable=False,
            unique=True,
        ),
        sa.Column("correo", sa.String(100), nullable=False, unique=True),
        sa.Column("nombre_usuario", sa.String(40), nullable=False, unique=True),
        sa.Column("contrasena_hash", sa.String(255), nullable=False),
        sa.Column("estado_cuenta", sa.String(25), nullable=False),
        sa.Column("intentos_fallidos", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("segundo_factor", sa.Boolean(), nullable=False),
        sa.Column("consentimiento_datos", sa.Boolean(), nullable=False),
        sa.Column("fecha_registro", FECHA, nullable=False),
        sa.Column("ultimo_acceso", FECHA, nullable=True),
        sa.Column("bloqueo_hasta", FECHA, nullable=True),
        sa.Column("totp_secreto_cifrado", sa.Text(), nullable=True),
        sa.CheckConstraint(_en("estado_cuenta", ESTADOS_CUENTA), name="ck_usuario_estado"),
        sa.CheckConstraint("intentos_fallidos >= 0", name="ck_usuario_intentos"),
    )
    rol = op.create_table(
        "rol",
        sa.Column("id_rol", sa.Uuid(), primary_key=True),
        sa.Column("nombre_rol", sa.String(30), nullable=False, unique=True),
        sa.Column("descripcion_rol", sa.String(200), nullable=True),
    )
    op.create_table(
        "usuario_rol",
        sa.Column("id_usuario_rol", sa.Uuid(), primary_key=True),
        sa.Column("id_usuario", sa.Uuid(), sa.ForeignKey("usuario.id_usuario"), nullable=False),
        sa.Column("id_rol", sa.Uuid(), sa.ForeignKey("rol.id_rol"), nullable=False),
        sa.Column("fecha_asignacion", FECHA, nullable=False),
        sa.Column("estado_asignacion", sa.String(20), nullable=False),
        sa.UniqueConstraint("id_usuario", "id_rol", name="uq_usuario_rol"),
        sa.CheckConstraint(
            _en("estado_asignacion", ("vigente", "revocada")), name="ck_usuario_rol_estado"
        ),
    )
    op.create_table(
        "codigo_activacion",
        sa.Column("id_codigo", sa.Uuid(), primary_key=True),
        sa.Column("id_usuario", sa.Uuid(), sa.ForeignKey("usuario.id_usuario"), nullable=False),
        sa.Column("codigo_hash", sa.String(255), nullable=False),
        sa.Column("fecha_emision", FECHA, nullable=False),
        sa.Column("fecha_expiracion", FECHA, nullable=False),
        sa.Column("intentos_codigo", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("utilizado", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.CheckConstraint("intentos_codigo BETWEEN 0 AND 5", name="ck_codigo_intentos"),
    )
    op.create_index("ix_codigo_usuario", "codigo_activacion", ["id_usuario"])
    op.create_table(
        "billetera",
        sa.Column("id_billetera", sa.Uuid(), primary_key=True),
        sa.Column(
            "id_usuario",
            sa.Uuid(),
            sa.ForeignKey("usuario.id_usuario"),
            nullable=False,
            unique=True,
        ),
        sa.Column("saldo_regular", sa.Integer(), nullable=False),
        sa.Column("saldo_promocional", sa.Integer(), nullable=False),
        sa.Column("fecha_actualizacion", FECHA, nullable=False),
        sa.CheckConstraint("saldo_regular >= 0", name="ck_billetera_regular"),
        sa.CheckConstraint("saldo_promocional >= 0", name="ck_billetera_promocional"),
    )
    paquete = op.create_table(
        "paquete_fichas",
        sa.Column("id_paquete", sa.Uuid(), primary_key=True),
        sa.Column("cantidad_fichas", sa.Integer(), nullable=False, unique=True),
        sa.Column("precio_simulado", sa.Numeric(10, 2), nullable=False),
        sa.Column("paquete_activo", sa.Boolean(), nullable=False),
        sa.CheckConstraint("cantidad_fichas IN (500, 1000, 2500, 5000)", name="ck_paquete_rn08"),
        sa.CheckConstraint("precio_simulado = cantidad_fichas * 0.10", name="ck_paquete_rn07"),
    )
    op.create_table(
        "transaccion",
        sa.Column("id_transaccion", sa.Uuid(), primary_key=True),
        sa.Column(
            "id_billetera", sa.Uuid(), sa.ForeignKey("billetera.id_billetera"), nullable=False
        ),
        sa.Column(
            "id_paquete", sa.Uuid(), sa.ForeignKey("paquete_fichas.id_paquete"), nullable=True
        ),
        sa.Column("id_partida", sa.Uuid(), nullable=True),
        sa.Column("tipo_transaccion", sa.String(20), nullable=False),
        sa.Column("tipo_ficha", sa.String(15), nullable=False),
        sa.Column("monto_fichas", sa.Integer(), nullable=False),
        sa.Column("valor_simulado", sa.Numeric(10, 2), nullable=True),
        sa.Column("saldo_resultante", sa.Integer(), nullable=False),
        sa.Column("fecha_transaccion", FECHA, nullable=False),
        sa.CheckConstraint("monto_fichas > 0", name="ck_transaccion_monto"),
        sa.CheckConstraint("saldo_resultante >= 0", name="ck_transaccion_saldo"),
        sa.CheckConstraint(_en("tipo_transaccion", TIPOS_TRANSACCION), name="ck_transaccion_tipo"),
        sa.CheckConstraint(_en("tipo_ficha", ("regular", "promocional")), name="ck_transaccion_ficha"),
    )
    op.create_index("ix_transaccion_billetera_fecha", "transaccion", ["id_billetera", "fecha_transaccion"])
    parametro = op.create_table(
        "parametro_limite",
        sa.Column("id_parametro", sa.Uuid(), primary_key=True),
        sa.Column("tipo_limite", sa.String(30), nullable=False, unique=True),
        sa.Column("unidad", sa.String(15), nullable=False),
        sa.Column("valor_minimo", sa.Integer(), nullable=False),
        sa.Column("valor_maximo", sa.Integer(), nullable=False),
        sa.Column("valor_defecto", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "valor_minimo <= valor_defecto AND valor_defecto <= valor_maximo",
            name="ck_parametro_rango",
        ),
    )
    op.create_table(
        "limite_juego",
        sa.Column("id_limite", sa.Uuid(), primary_key=True),
        sa.Column("id_usuario", sa.Uuid(), sa.ForeignKey("usuario.id_usuario"), nullable=False),
        sa.Column(
            "id_parametro", sa.Uuid(), sa.ForeignKey("parametro_limite.id_parametro"), nullable=False
        ),
        sa.Column("valor_limite", sa.Integer(), nullable=False),
        sa.Column("valor_pendiente", sa.Integer(), nullable=True),
        sa.Column("fecha_vigencia_cambio", FECHA, nullable=True),
        sa.Column("fecha_actualizacion", FECHA, nullable=False),
        sa.UniqueConstraint("id_usuario", "id_parametro", name="uq_limite_usuario"),
    )
    op.create_table(
        "alerta_limite",
        sa.Column("id_alerta", sa.Uuid(), primary_key=True),
        sa.Column("id_limite", sa.Uuid(), sa.ForeignKey("limite_juego.id_limite"), nullable=False),
        sa.Column("porcentaje_consumo", sa.SmallInteger(), nullable=False),
        sa.Column("accion_aplicada", sa.String(20), nullable=False),
        sa.Column("fecha_alerta", FECHA, nullable=False),
        sa.CheckConstraint("porcentaje_consumo IN (80, 100)", name="ck_alerta_porcentaje"),
    )
    op.create_table(
        "pausa_juego",
        sa.Column("id_pausa", sa.Uuid(), primary_key=True),
        sa.Column("id_usuario", sa.Uuid(), sa.ForeignKey("usuario.id_usuario"), nullable=False),
        sa.Column("duracion", sa.String(10), nullable=False),
        sa.Column("fecha_inicio", FECHA, nullable=False),
        sa.Column("fecha_fin", FECHA, nullable=False),
        sa.CheckConstraint(_en("duracion", ("24h", "7d", "30d")), name="ck_pausa_duracion"),
        sa.CheckConstraint("fecha_fin > fecha_inicio", name="ck_pausa_fechas"),
    )
    op.create_index("ix_pausa_usuario", "pausa_juego", ["id_usuario"])

    # ------------------------------------------------------------------ semillas
    op.bulk_insert(
        rol,
        [
            {"id_rol": uuid.uuid5(ESPACIO, nombre), "nombre_rol": nombre, "descripcion_rol": desc}
            for nombre, desc in (
                ("jugador", "Compra, canjea y apuesta fichas; configura sus límites."),
                ("administrador", "Gestiona cuentas, juegos y estadísticas; no modifica saldos."),
                ("auditor_cumplimiento", "Solo lectura de auditoría, estadísticas y casos."),
            )
        ],
    )
    op.bulk_insert(
        paquete,
        [
            {
                "id_paquete": uuid.uuid5(ESPACIO, f"paquete-{cantidad}"),
                "cantidad_fichas": cantidad,
                "precio_simulado": Decimal(cantidad) * Decimal("0.10"),
                "paquete_activo": True,
            }
            for cantidad in (500, 1000, 2500, 5000)
        ],
    )
    op.bulk_insert(
        parametro,
        [
            {
                "id_parametro": uuid.uuid5(ESPACIO, tipo),
                "tipo_limite": tipo,
                "unidad": unidad,
                "valor_minimo": minimo,
                "valor_maximo": maximo,
                "valor_defecto": defecto,
            }
            for tipo, unidad, minimo, maximo, defecto in (
                ("compras_diarias", "compras", 1, 5, 3),
                ("apuesta_diaria", "fichas", 100, 5000, 2000),
                ("tiempo_sesion", "minutos", 30, 240, 120),
            )
        ],
    )

    # Cada transacción es inmutable: la aplicación nunca la modifica ni la borra.
    op.execute(
        """
        DO $$
        BEGIN
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_usuarios') THEN
            REVOKE UPDATE, DELETE, TRUNCATE ON transaccion FROM app_usuarios;
            REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON rol, paquete_fichas, parametro_limite
              FROM app_usuarios;
          END IF;
        END $$;
        """
    )


def downgrade() -> None:
    for tabla in (
        "pausa_juego",
        "alerta_limite",
        "limite_juego",
        "parametro_limite",
        "transaccion",
        "paquete_fichas",
        "billetera",
        "codigo_activacion",
        "usuario_rol",
        "rol",
        "usuario",
        "persona",
    ):
        op.drop_table(tabla)
