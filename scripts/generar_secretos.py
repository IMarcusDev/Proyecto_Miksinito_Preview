"""Crea ``.env`` a partir de ``.env.example`` con valores aleatorios y las claves JWT RS256.

Uso:
    python scripts/generar_secretos.py            # no sobrescribe lo existente
    python scripts/generar_secretos.py --forzar   # regenera todo (¡invalida sesiones y BD!)

Las contraseñas solo usan caracteres seguros para URL (las URLs de BD no requieren escape).
Los archivos generados (.env y secretos/) están en .gitignore y nunca se versionan.
"""

from __future__ import annotations

import argparse
import re
import secrets
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

RAIZ = Path(__file__).resolve().parent.parent
PATRON_SECRETO = re.compile(r"^(?P<clave>(PG_ADMIN_CLAVE|CLAVE|TOKEN|GRAFANA_CLAVE)[A-Z_]*)=\s*$")


def generar_env(origen: Path, destino: Path) -> int:
    lineas = []
    generados = 0
    for linea in origen.read_text(encoding="utf-8").splitlines():
        coincidencia = PATRON_SECRETO.match(linea)
        if coincidencia:
            linea = f"{coincidencia['clave']}={secrets.token_urlsafe(24)}"
            generados += 1
        lineas.append(linea)
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
    return generados


def generar_claves_jwt(carpeta: Path) -> None:
    carpeta.mkdir(exist_ok=True)
    privada = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    (carpeta / "jwt_privada.pem").write_bytes(
        privada.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    (carpeta / "jwt_publica.pem").write_bytes(
        privada.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )


def main() -> int:
    analizador = argparse.ArgumentParser(
        description="Genera .env y secretos/ para el entorno local"
    )
    analizador.add_argument("--forzar", action="store_true", help="sobrescribe .env y las claves")
    analizador.add_argument("--destino", type=Path, default=RAIZ / ".env")
    opciones = analizador.parse_args()

    if opciones.destino.exists() and not opciones.forzar:
        print(f"= {opciones.destino.name} ya existe (usa --forzar para regenerarlo)")
    else:
        total = generar_env(RAIZ / ".env.example", opciones.destino)
        print(f"+ {opciones.destino.name} con {total} secretos aleatorios")

    carpeta = RAIZ / "secretos"
    if (carpeta / "jwt_privada.pem").exists() and not opciones.forzar:
        print("= secretos/jwt_*.pem ya existen")
    else:
        generar_claves_jwt(carpeta)
        print("+ secretos/jwt_privada.pem y secretos/jwt_publica.pem (RS256, 2048 bits)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
