"""Publica el catálogo de servicios como salidas de GitHub Actions (fuente única: servicios.toml).

Salidas:
    rutas     JSON con las carpetas de los servicios Python (matriz de calidad y pruebas).
    imagenes  JSON con {nombre, ruta} de cada imagen Docker, incluido el frontend.
    con_bd    JSON con las carpetas de los servicios que tienen base de datos.
"""

import json
import os
import sys
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def main() -> int:
    servicios = tomllib.loads((RAIZ / "scripts" / "servicios.toml").read_text(encoding="utf-8"))[
        "servicio"
    ]
    rutas = [s["ruta"] for s in servicios]
    imagenes = [{"nombre": s["nombre_servicio"], "ruta": s["ruta"]} for s in servicios]
    imagenes.append({"nombre": "frontend", "ruta": "frontend"})
    con_bd = [s["ruta"] for s in servicios if "bd" in s]

    salidas = {"rutas": rutas, "imagenes": imagenes, "con_bd": con_bd}
    destino = os.environ.get("GITHUB_OUTPUT")
    lineas = [f"{clave}={json.dumps(valor)}" for clave, valor in salidas.items()]
    if destino:
        with open(destino, "a", encoding="utf-8") as archivo:
            archivo.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
