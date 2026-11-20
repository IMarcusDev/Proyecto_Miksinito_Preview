"""Hook de pre-commit: ejecuta ``mypy --strict`` en cada servicio con archivos modificados.

Todos los servicios tienen un paquete llamado ``app``; por eso mypy se ejecuta por separado
dentro de cada carpeta, con la configuración de su propio pyproject.toml.
"""

import subprocess
import sys
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def main(archivos: list[str]) -> int:
    servicios = tomllib.loads((RAIZ / "scripts" / "servicios.toml").read_text(encoding="utf-8"))
    rutas = [s["ruta"] for s in servicios["servicio"]]
    posix = [Path(archivo).as_posix() for archivo in archivos]
    afectados = sorted({r for r in rutas for a in posix if a.startswith(r + "/")})
    codigo = 0
    for ruta in afectados:
        print(f"mypy: {ruta}")
        resultado = subprocess.run([sys.executable, "-m", "mypy"], cwd=RAIZ / ruta, check=False)
        codigo = codigo or resultado.returncode
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
