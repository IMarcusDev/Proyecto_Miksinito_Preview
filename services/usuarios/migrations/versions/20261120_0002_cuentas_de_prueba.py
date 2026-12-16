"""Administrador y auditor de prueba con segundo factor (TOTP) ya enrolado.

Las credenciales vienen del entorno (ADMIN_PRUEBA_* y AUDITOR_PRUEBA_*, generadas por
scripts/generar_secretos.py); si faltan, no se crea nada. Nunca se versionan credenciales.

Revisión: 0002_cuentas_de_prueba
Anterior: 0001_modelo_usuarios
Fecha: 2026-11-20
"""

import os
import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

import bcrypt
import sqlalchemy as sa
from alembic import op

from app.infrastructure.adaptadores import CifradorFernet

revision: str = "0002_cuentas_de_prueba"
down_revision: str | None = "0001_modelo_usuarios"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ESPACIO = uuid.UUID("8f2a1c4e-2b7d-4c1e-9a6f-3d5b7e9c1a20")

# (prefijo de variables, rol, nombre de usuario, nombres, apellidos, cédula de prueba, nacimiento)
CUENTAS = (
    ("ADMIN_PRUEBA", "administrador", "admin.prueba", "Jorge", "Salazar", "1103551113", "1984-02-10"),
    ("AUDITOR_PRUEBA", "auditor_cumplimiento", "auditor.prueba", "Lucía", "Andrade", "1700000001", "1979-07-23"),
)


def upgrade() -> None:
    clave_cifrado = os.environ.get("CLAVE_CIFRADO_DATOS", "")
    clave_hmac = os.environ.get("CLAVE_HMAC", "")
    if not clave_cifrado or not clave_hmac:
        return
    cifrador = CifradorFernet(clave_cifrado, clave_hmac)
    ahora = datetime.now(UTC)
    for prefijo, rol, alias, nombres, apellidos, cedula, nacimiento in CUENTAS:
        correo = os.environ.get(f"{prefijo}_CORREO")
        clave = os.environ.get(f"{prefijo}_CLAVE")
        totp = os.environ.get(f"{prefijo}_TOTP")
        if not (correo and clave and totp):
            continue
        id_persona = uuid.uuid5(ESPACIO, f"persona-{alias}")
        id_usuario = uuid.uuid5(ESPACIO, f"usuario-{alias}")
        op.execute(
            sa.text(
                "INSERT INTO persona (id_persona, cedula_cifrada, cedula_hash, cedula_ultimos4, "
                "nombres, apellidos, fecha_nacimiento_cifrada, estado_verificacion, "
                "fecha_verificacion) VALUES (:id, :cc, :ch, :u4, :n, :a, :nacimiento, 'verificada', :f) "
                "ON CONFLICT DO NOTHING"
            ).bindparams(
                id=id_persona,
                cc=cifrador.cifrar(cedula),
                ch=cifrador.hash_cedula(cedula),
                u4=cedula[-4:],
                n=nombres,
                a=apellidos,
                nacimiento=cifrador.cifrar(nacimiento),
                f=ahora,
            )
        )
        op.execute(
            sa.text(
                "INSERT INTO usuario (id_usuario, id_persona, correo, nombre_usuario, "
                "contrasena_hash, estado_cuenta, intentos_fallidos, segundo_factor, "
                "consentimiento_datos, fecha_registro, totp_secreto_cifrado) VALUES "
                "(:id, :p, :c, :alias, :h, 'activa', 0, true, true, :f, :t) ON CONFLICT DO NOTHING"
            ).bindparams(
                id=id_usuario,
                p=id_persona,
                c=correo,
                alias=alias,
                h=bcrypt.hashpw(clave.encode(), bcrypt.gensalt(12)).decode(),
                f=ahora,
                t=cifrador.cifrar(totp),
            )
        )
        op.execute(
            sa.text(
                "INSERT INTO usuario_rol (id_usuario_rol, id_usuario, id_rol, fecha_asignacion, "
                "estado_asignacion) VALUES (:id, :u, :r, :f, 'vigente') ON CONFLICT DO NOTHING"
            ).bindparams(
                id=uuid.uuid5(ESPACIO, f"usuario-rol-{alias}"),
                u=id_usuario,
                r=uuid.uuid5(ESPACIO, rol),
                f=ahora,
            )
        )


def downgrade() -> None:
    for _, _, alias, *_ in CUENTAS:
        id_usuario = uuid.uuid5(ESPACIO, f"usuario-{alias}")
        op.execute(sa.text("DELETE FROM usuario_rol WHERE id_usuario = :u").bindparams(u=id_usuario))
        op.execute(sa.text("DELETE FROM usuario WHERE id_usuario = :u").bindparams(u=id_usuario))
        op.execute(
            sa.text("DELETE FROM persona WHERE id_persona = :p").bindparams(
                p=uuid.uuid5(ESPACIO, f"persona-{alias}")
            )
        )
