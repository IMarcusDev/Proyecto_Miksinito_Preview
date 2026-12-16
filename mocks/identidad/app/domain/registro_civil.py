"""Registro simulado de personas (SUP-03): cédulas de prueba con fechas de nacimiento fijas.

| Cédula     | Caso                                   | Fecha registrada |
|------------|----------------------------------------|------------------|
| 1712345675 | Ana Torres, 20 años (PA-01)            | 2006-05-14       |
| 1723456784 | Aspirante de 17 años (PA-02)           | 2009-08-15       |
| 1734567892 | No coincide (se envía otra fecha)      | 1990-01-01       |
| 1745678902 | El servicio no responde (timeout)      | —                |
| 1756789010 | Adulto para el caso de cédula duplicada| 1985-03-20       |
| 1103551113 | Administrador de prueba                | 1984-02-10       |
| 1700000001 | Auditor de prueba                      | 1979-07-23       |

Población sintética: cualquier cédula válida de Guayas (prefijo 09) se confirma con la fecha
enviada; sirve para pruebas E2E repetibles y de carga. Cualquier otra cédula no se encuentra.
"""

from dataclasses import dataclass
from datetime import date
from typing import Final, Literal

CEDULA_SIN_RESPUESTA: Final = "1745678902"
PREFIJO_SINTETICO: Final = "09"

REGISTRO: Final[dict[str, tuple[str, date]]] = {
    "1712345675": ("ANA TORRES", date(2006, 5, 14)),
    "1723456784": ("LUIS PAREDES", date(2009, 8, 15)),
    "1734567892": ("MARIA CEDENO", date(1990, 1, 1)),
    "1756789010": ("CARLOS VERA", date(1985, 3, 20)),
    "1103551113": ("JORGE SALAZAR", date(1984, 2, 10)),
    "1700000001": ("LUCIA ANDRADE", date(1979, 7, 23)),
}

Motivo = Literal["NO_ENCONTRADA", "FECHA_NO_COINCIDE"]


@dataclass(frozen=True)
class Verificacion:
    coincide: bool
    motivo: Motivo | None = None


def verificar(cedula: str, fecha_nacimiento: date) -> Verificacion:
    registrada = REGISTRO.get(cedula)
    if registrada is None:
        if cedula.startswith(PREFIJO_SINTETICO):
            return Verificacion(True)
        return Verificacion(False, "NO_ENCONTRADA")
    if registrada[1] != fecha_nacimiento:
        return Verificacion(False, "FECHA_NO_COINCIDE")
    return Verificacion(True)
