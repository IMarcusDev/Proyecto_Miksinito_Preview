"""Genera microservicios a partir de ``templates/microservicio``.

Uso:
    python scripts/generar_servicio.py --todos            # genera los que falten del catálogo
    python scripts/generar_servicio.py usuarios ruleta    # genera los indicados
    python scripts/generar_servicio.py ruleta --forzar    # sobrescribe (¡cuidado!)

Marcadores de la plantilla:
    __SERVICIO__, __NOMBRE_SERVICIO__, __TITULO__, __PUERTO__, __COBERTURA__,
    __BD__, __PUERTO_BD__, __ROL_BD__
    Bloques ``# <bd> ... # </bd>`` (solo con base de datos) y
    ``# <sin-bd> ... # </sin-bd>`` (solo sin base de datos).
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = RAIZ / "templates" / "microservicio"
CATALOGO = RAIZ / "scripts" / "servicios.toml"

SOLO_CON_BD = (
    "alembic.ini",
    "migrations",
    "app/infrastructure/bd.py",
    "app/infrastructure/modelos.py",
    "tests/integration/test_bd_real.py",
)
IGNORAR = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv", ".coverage"}
EXTENSIONES_TEXTO = {".py", ".toml", ".ini", ".md", ".sh", ".mako", ".txt", ""}
MARCADORES = {"# <bd>": ("bd", True), "# </bd>": ("bd", False)}
MARCADORES |= {"# <sin-bd>": ("sin-bd", True), "# </sin-bd>": ("sin-bd", False)}


@dataclass(frozen=True)
class Servicio:
    nombre: str
    nombre_servicio: str
    ruta: str
    titulo: str
    puerto: int
    cobertura: int
    bd: str | None = None
    puerto_bd: int | None = None

    @property
    def con_bd(self) -> bool:
        return self.bd is not None

    def reemplazos(self) -> dict[str, str]:
        return {
            "__NOMBRE_SERVICIO__": self.nombre_servicio,
            "__SERVICIO__": self.nombre,
            "__TITULO__": self.titulo,
            "__PUERTO_BD__": str(self.puerto_bd or ""),
            "__PUERTO__": str(self.puerto),
            "__COBERTURA__": str(self.cobertura),
            "__ROL_BD__": f"app_{self.nombre}",
            "__BD__": self.bd or "",
        }


def cargar_catalogo() -> dict[str, Servicio]:
    datos = tomllib.loads(CATALOGO.read_text(encoding="utf-8"))
    return {item["nombre"]: Servicio(**item) for item in datos["servicio"]}


def procesar_bloques(texto: str, con_bd: bool) -> str:
    """Elimina las líneas de marcador y el contenido de los bloques que no aplican."""
    activos = {"bd": con_bd, "sin-bd": not con_bd}
    pila: list[str] = []
    salida: list[str] = []
    for linea in texto.splitlines(keepends=True):
        marcador = MARCADORES.get(linea.strip())
        if marcador:
            bloque, abre = marcador
            if abre:
                pila.append(bloque)
            else:
                pila.pop()
            continue
        if all(activos[bloque] for bloque in pila):
            salida.append(linea)
    if pila:
        raise ValueError(f"Bloque sin cerrar: {pila}")
    return "".join(salida)


def generar(servicio: Servicio, forzar: bool = False) -> Path:
    destino = RAIZ / servicio.ruta
    if destino.exists() and any(destino.iterdir()):
        if not forzar:
            raise FileExistsError(f"{servicio.ruta} ya existe; usa --forzar para sobrescribir")
        shutil.rmtree(destino)

    shutil.copytree(PLANTILLA, destino, ignore=shutil.ignore_patterns(*IGNORAR), dirs_exist_ok=True)
    if not servicio.con_bd:
        for relativa in SOLO_CON_BD:
            ruta = destino / relativa
            if ruta.is_dir():
                shutil.rmtree(ruta)
            elif ruta.exists():
                ruta.unlink()

    for archivo in destino.rglob("*"):
        if archivo.is_file() and (
            archivo.suffix in EXTENSIONES_TEXTO or archivo.name == "Dockerfile"
        ):
            texto = procesar_bloques(archivo.read_text(encoding="utf-8"), servicio.con_bd)
            for marcador, valor in servicio.reemplazos().items():
                texto = texto.replace(marcador, valor)
            archivo.write_text(texto, encoding="utf-8", newline="\n")
    formatear(destino)
    return destino


def formatear(destino: Path) -> None:
    """Normaliza importaciones y formato tras quitar los bloques (requiere ruff instalado)."""
    if importlib.util.find_spec("ruff") is None:
        print("  aviso: ruff no está instalado; ejecuta `ruff format` en el servicio generado")
        return
    ruff = [sys.executable, "-m", "ruff"]
    subprocess.run(
        [*ruff, "check", "--select", "I", "--fix", "--quiet", "."], cwd=destino, check=True
    )
    subprocess.run([*ruff, "format", "--quiet", "."], cwd=destino, check=True)


def main(argumentos: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analizador.add_argument("nombres", nargs="*", help="servicios del catálogo a generar")
    analizador.add_argument("--todos", action="store_true", help="genera los que no existan")
    analizador.add_argument("--forzar", action="store_true", help="sobrescribe si ya existe")
    opciones = analizador.parse_args(argumentos)

    catalogo = cargar_catalogo()
    desconocidos = set(opciones.nombres) - catalogo.keys()
    if desconocidos:
        analizador.error(f"servicios desconocidos: {', '.join(sorted(desconocidos))}")

    seleccion = (
        list(catalogo.values()) if opciones.todos else [catalogo[n] for n in opciones.nombres]
    )
    for servicio in seleccion:
        destino = RAIZ / servicio.ruta
        if opciones.todos and destino.exists() and any(destino.iterdir()) and not opciones.forzar:
            print(f"= {servicio.ruta} (ya existe)")
            continue
        generar(servicio, opciones.forzar)
        tipo = "con BD" if servicio.con_bd else "sin BD"
        print(f"+ {servicio.ruta} ({tipo}, puerto {servicio.puerto})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
