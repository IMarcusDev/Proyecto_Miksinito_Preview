"""Crea ``.env`` a partir de ``.env.example`` con valores aleatorios y las claves JWT RS256.

Uso:
    python scripts/generar_secretos.py            # no sobrescribe lo existente
    python scripts/generar_secretos.py --forzar   # regenera todo (¡invalida sesiones y BD!)

Las contraseñas solo usan caracteres seguros para URL (las URLs de BD no requieren escape).
Los archivos generados (.env y secretos/) están en .gitignore y nunca se versionan.
"""

from __future__ import annotations

import argparse
import base64
import re
import secrets
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

RAIZ = Path(__file__).resolve().parent.parent
PATRON_SECRETO = re.compile(r"^(?P<clave>[A-Z_]*(CLAVE|TOKEN|TOTP)[A-Z_]*)=\s*$")
PATRON_VARIABLE = re.compile(r"^(?P<clave>[A-Z][A-Z0-9_]*)=")


def valor_secreto(clave: str) -> str:
    """Valor aleatorio con el formato que espera cada tipo de secreto."""
    if clave == "CLAVE_CIFRADO_DATOS":
        return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()  # clave Fernet
    if clave.endswith("_TOTP"):
        return base64.b32encode(secrets.token_bytes(20)).decode()  # secreto TOTP base32
    if clave.endswith("_PRUEBA_CLAVE"):
        return f"Prueba{secrets.token_hex(6)}7"  # cumple RNF-02: letras y números
    return secrets.token_urlsafe(24)


def _resolver(linea: str) -> tuple[str, bool]:
    coincidencia = PATRON_SECRETO.match(linea)
    if coincidencia:
        return f"{coincidencia['clave']}={valor_secreto(coincidencia['clave'])}", True
    return linea, False


def generar_env(origen: Path, destino: Path) -> int:
    lineas = []
    generados = 0
    for linea in origen.read_text(encoding="utf-8").splitlines():
        linea, generado = _resolver(linea)
        generados += generado
        lineas.append(linea)
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
    return generados


def completar_env(origen: Path, destino: Path) -> int:
    """Agrega al .env existente las variables nuevas de .env.example sin tocar las actuales."""
    existentes = {
        m["clave"]
        for linea in destino.read_text(encoding="utf-8").splitlines()
        if (m := PATRON_VARIABLE.match(linea))
    }
    nuevas = []
    for linea in origen.read_text(encoding="utf-8").splitlines():
        variable = PATRON_VARIABLE.match(linea)
        if variable and variable["clave"] not in existentes:
            nuevas.append(_resolver(linea)[0])
    if nuevas:
        with destino.open("a", encoding="utf-8", newline="\n") as archivo:
            archivo.write("\n# Agregadas por generar_secretos.py\n" + "\n".join(nuevas) + "\n")
    return len(nuevas)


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
        agregadas = completar_env(RAIZ / ".env.example", opciones.destino)
        print(f"= {opciones.destino.name} ya existe; variables nuevas agregadas: {agregadas}")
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
