import json
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from jsonschema import Draft202012Validator

from app.api.juego import Accion, EstadoMano, Jugada, actuar, iniciar
from app.domain import cartas
from app.infrastructure.configuracion import obtener_configuracion

CONTRATOS = Path(__file__).resolve().parents[4] / "contracts" / "juego"
ENTRADA = Draft202012Validator(
    json.loads((CONTRATOS / "resolver_apuesta.schema.json").read_text(encoding="utf-8"))
)
SALIDA = Draft202012Validator(
    json.loads((CONTRATOS / "resultado_apuesta.schema.json").read_text(encoding="utf-8"))
)

JUGADA = Jugada(
    monto=100,
    minimo=25,
    maximo=800,
    version=1,
    pagos={"natural": Decimal("2.50"), "ganadora": Decimal(2), "empate": Decimal(1)},
)


def test_baraja_y_puntuacion_de_ases() -> None:
    assert len(set(cartas.barajar())) == 52
    assert cartas.puntos(["A♠", "A♣", "9♦"]) == 21
    assert cartas.puntos(["A♥", "7♣", "9♦"]) == 17


@pytest.mark.parametrize(
    ("reparto", "desenlace", "premio"),
    [
        (["A♠", "7♥", "K♠", "8♥"], "natural", 250),
        (["A♠", "A♥", "K♠", "K♥"], "empate", 100),
        (["7♠", "A♥", "8♠", "K♥"], "perdida", 0),
    ],
)
async def test_cp10_naturales(
    monkeypatch: pytest.MonkeyPatch,
    reparto: list[str],
    desenlace: str,
    premio: int,
) -> None:
    monkeypatch.setattr(cartas, "barajar", lambda: list(reversed(reparto)))
    mano = await iniciar(JUGADA)
    assert mano.vista.desenlace == desenlace
    assert mano.premio == premio
    assert len(mano.vista.banca) == 2


async def test_cp10_banca_pide_hasta_16_y_se_planta_en_17_suave() -> None:
    estado = EstadoMano(mazo=["K♣", "2♣"], jugador=["10♠", "7♠"], banca=["A♥", "4♥"])
    mano = await actuar(Accion(**JUGADA.model_dump(), accion="plantarse", estado=estado))
    assert mano.vista.banca == ["A♥", "4♥", "2♣"]
    assert mano.estado.mazo == ["K♣"]
    assert mano.vista.desenlace == "empate"
    assert mano.premio == 100


async def test_cp10_pedir_y_pasarse() -> None:
    estado = EstadoMano(mazo=["K♣", "2♣"], jugador=["10♠", "7♠"], banca=["A♥", "4♥"])
    sigue = await actuar(Accion(**JUGADA.model_dump(), accion="pedir", estado=estado))
    assert sigue.vista.puntos_jugador == 19
    assert sigue.vista.banca == ["A♥"]
    assert sigue.vista.puntos_banca is None
    termina = await actuar(Accion(**JUGADA.model_dump(), accion="pedir", estado=sigue.estado))
    assert termina.vista.desenlace == "perdida"
    assert termina.vista.banca == ["A♥", "4♥"]
    assert termina.premio == 0


async def test_ijuego_inicio_reserva_el_mazo_para_servicios(
    cliente: httpx.AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TOKEN_SERVICIO", "token-local-de-pruebas")
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(cartas, "barajar", lambda: ["7♥", "9♠", "6♥", "8♠"])
    ruta = "/interno/juego/iniciar"
    datos = JUGADA.model_dump(mode="json")
    ENTRADA.validate(datos)
    assert (await cliente.post(ruta, json=datos)).status_code == 403
    r = await cliente.post(ruta, json=datos, headers={"X-Token-Servicio": "token-local-de-pruebas"})
    assert r.status_code == 200
    SALIDA.validate(r.json())
    assert r.json()["vista"]["banca"] == ["6♥"]
    assert r.json()["estado"]["banca"] == ["6♥", "7♥"]
