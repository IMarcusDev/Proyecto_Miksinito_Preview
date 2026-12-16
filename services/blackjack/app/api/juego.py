"""IJuego sin estado. Solo el orquestador recibe el mazo y la mano completa de la banca."""

from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.api.dependencias import requiere_servicio_interno
from app.domain import cartas
from app.domain.errores import ErrorReglaNegocio, ErrorValidacion

router = APIRouter(prefix="/interno/juego", dependencies=[Depends(requiere_servicio_interno)])

Carta = Annotated[str, Field(pattern=r"^(A|[2-9]|10|[JQK])[♠♥♦♣]$")]
Desenlace = Literal["en_curso", "ganadora", "natural", "empate", "perdida"]


class Jugada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    monto: StrictInt = Field(gt=0)
    minimo: StrictInt = Field(gt=0)
    maximo: StrictInt = Field(gt=0)
    version: StrictInt = Field(ge=1)
    pagos: dict[str, Decimal]


class EstadoMano(BaseModel):
    mazo: list[Carta] = Field(max_length=52)
    jugador: list[Carta] = Field(min_length=2)
    banca: list[Carta] = Field(min_length=2)


class Accion(Jugada):
    accion: Literal["pedir", "plantarse"]
    estado: EstadoMano


class VistaMano(BaseModel):
    jugador: list[Carta]
    banca: list[Carta]
    puntos_jugador: int
    puntos_banca: int | None
    desenlace: Desenlace


class ResultadoMano(BaseModel):
    estado: EstadoMano
    vista: VistaMano
    premio: int


def validar(jugada: Jugada) -> None:
    if not jugada.minimo <= jugada.monto <= jugada.maximo:
        raise ErrorReglaNegocio("Apuesta fuera del rango vigente.", regla="RN-14")
    if any(
        jugada.pagos.get(nombre, Decimal(0)) <= 0 for nombre in ("ganadora", "natural", "empate")
    ):
        raise ErrorValidacion("Falta un pago vigente de blackjack.", regla="RN-18")


def _respuesta(jugada: Jugada, estado: EstadoMano, desenlace: Desenlace) -> ResultadoMano:
    en_curso = desenlace == "en_curso"
    return ResultadoMano(
        estado=estado,
        vista=VistaMano(
            jugador=estado.jugador,
            banca=estado.banca[:1] if en_curso else estado.banca,
            puntos_jugador=cartas.puntos(estado.jugador),
            puntos_banca=None if en_curso else cartas.puntos(estado.banca),
            desenlace=desenlace,
        ),
        premio=int(jugada.monto * jugada.pagos.get(desenlace, Decimal(0))) if not en_curso else 0,
    )


@router.post("/iniciar")
async def iniciar(jugada: Jugada) -> ResultadoMano:
    validar(jugada)
    mazo = cartas.barajar()
    primera, visible, segunda, oculta = (mazo.pop() for _ in range(4))
    estado = EstadoMano(mazo=mazo, jugador=[primera, segunda], banca=[visible, oculta])
    del_jugador, de_banca = cartas.natural(estado.jugador), cartas.natural(estado.banca)
    if del_jugador and de_banca:
        return _respuesta(jugada, estado, "empate")
    if del_jugador:
        return _respuesta(jugada, estado, "natural")
    return _respuesta(jugada, estado, "perdida" if de_banca else "en_curso")


@router.post("/actuar")
async def actuar(jugada: Accion) -> ResultadoMano:
    validar(jugada)
    estado = jugada.estado
    if jugada.accion == "pedir":
        estado.jugador.append(estado.mazo.pop())
        return _respuesta(
            jugada, estado, "perdida" if cartas.puntos(estado.jugador) > 21 else "en_curso"
        )
    while cartas.puntos(estado.banca) < 17:
        estado.banca.append(estado.mazo.pop())
    jugador, banca = cartas.puntos(estado.jugador), cartas.puntos(estado.banca)
    if banca > 21 or jugador > banca:
        return _respuesta(jugada, estado, "ganadora")
    return _respuesta(jugada, estado, "empate" if jugador == banca else "perdida")
