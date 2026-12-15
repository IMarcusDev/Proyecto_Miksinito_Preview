"""Implementación interna de IJuego. El orquestador envía la configuración vigente."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.api.dependencias import requiere_servicio_interno
from app.domain.errores import ErrorReglaNegocio, ErrorValidacion
from app.domain.rodillos import calcular_premio, generar_resultado

router = APIRouter(prefix="/interno/juego", dependencies=[Depends(requiere_servicio_interno)])


class JugadaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    monto: StrictInt = Field(gt=0)
    minimo: StrictInt = Field(gt=0)
    maximo: StrictInt = Field(gt=0)
    version: StrictInt = Field(ge=1)
    pagos: dict[str, StrictInt]


class JugadaRespuesta(BaseModel):
    resultado: tuple[str, str, str]
    premio: int


@router.post("/resolver")
async def resolver(jugada: JugadaEntrada) -> JugadaRespuesta:
    if not jugada.minimo <= jugada.monto <= jugada.maximo:
        raise ErrorReglaNegocio("Apuesta fuera del rango vigente.", regla="RN-14")
    if jugada.version != 1 or any(factor <= 0 for factor in jugada.pagos.values()):
        raise ErrorValidacion("Configuración de tragamonedas inválida.", regla="RN-18")
    resultado = generar_resultado()
    return JugadaRespuesta(
        resultado=resultado, premio=calcular_premio(resultado, jugada.monto, jugada.pagos)
    )
