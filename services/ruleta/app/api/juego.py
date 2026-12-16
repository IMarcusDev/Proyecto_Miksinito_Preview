"""Implementación de IJuego para partidas con varias apuestas."""

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.api.dependencias import requiere_servicio_interno
from app.domain import rueda
from app.domain.errores import ErrorReglaNegocio, ErrorValidacion

router = APIRouter(prefix="/interno/juego", dependencies=[Depends(requiere_servicio_interno)])


class Linea(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: str
    seleccion: str
    monto: StrictInt = Field(gt=0)


class Jugada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    monto: StrictInt = Field(gt=0)
    minimo: StrictInt = Field(gt=0)
    maximo: StrictInt = Field(gt=0)
    version: StrictInt = Field(ge=1)
    pagos: dict[str, StrictInt]
    apuestas: list[Linea] = Field(min_length=1, max_length=1000)


class Liquidacion(BaseModel):
    resultado: tuple[str, str]
    premio: int
    pagos_apuestas: list[int]


def verificar(jugada: Jugada) -> None:
    if not jugada.minimo <= jugada.monto <= jugada.maximo:
        raise ErrorReglaNegocio("Apuesta fuera del rango vigente.", regla="RN-14")
    if sum(a.monto for a in jugada.apuestas) != jugada.monto:
        raise ErrorValidacion("El total difiere de la suma de las apuestas.", regla="RN-14")
    for apuesta in jugada.apuestas:
        if apuesta.seleccion not in rueda.COBERTURAS.get(apuesta.tipo, {}):
            raise ErrorValidacion("Selección de ruleta inválida.", regla="RN-14")
        if jugada.pagos.get(apuesta.tipo, 0) <= 0:
            raise ErrorValidacion("Falta un pago vigente para esta apuesta.", regla="RN-18")


@router.post("/validar", status_code=204, response_class=Response)
async def validar(jugada: Jugada) -> None:
    verificar(jugada)


@router.post("/resolver")
async def resolver(jugada: Jugada) -> Liquidacion:
    verificar(jugada)
    numero = rueda.girar()
    pagos = [
        a.monto * jugada.pagos[a.tipo] if numero in rueda.COBERTURAS[a.tipo][a.seleccion] else 0
        for a in jugada.apuestas
    ]
    return Liquidacion(
        resultado=(str(numero), rueda.color(numero)), premio=sum(pagos), pagos_apuestas=pagos
    )
