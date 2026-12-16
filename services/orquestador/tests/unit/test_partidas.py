"""Pruebas de transición y fallos parciales de la saga HU-06."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import httpx
import pytest

from app.application import partidas
from app.domain.errores import ErrorReglaNegocio, ErrorServicioExterno
from app.infrastructure import juegos_http
from app.infrastructure.modelos import (
    Apuesta,
    ConfiguracionJuego,
    Juego,
    Partida,
    ReglaPago,
    SesionJuego,
)


@pytest.fixture
def partida() -> Partida:
    return Partida(
        id_partida=uuid4(),
        id_configuracion=uuid4(),
        id_sesion=uuid4(),
        monto_apostado=50,
        monto_premio=0,
        ip_origen="127.0.0.1",
        fase_saga="debito",
        estado_partida="en_curso",
    )


def _bd() -> MagicMock:
    db = MagicMock()
    db.scalar = AsyncMock()
    db.execute = AsyncMock(return_value=MagicMock())
    db.scalars = AsyncMock(return_value=MagicMock())
    db.get = AsyncMock()
    return db


async def test_cierra_con_premio_tras_persistir_resultado(
    partida: Partida, monkeypatch: pytest.MonkeyPatch
) -> None:
    db = _bd()
    usuario = uuid4()
    saldo = juegos_http.SaldoJuego(
        saldo_regular=14_950, saldo_promocional=0, apostado_hoy=50, limite_apuestas=2000
    )
    movimiento = AsyncMock(return_value=saldo)
    auditar = AsyncMock()
    resolver = AsyncMock(return_value=juegos_http.ResultadoJuego(resultado=["7"] * 3, premio=2500))
    monkeypatch.setattr(juegos_http, "movimiento", movimiento)
    monkeypatch.setattr(juegos_http, "auditar", auditar)
    monkeypatch.setattr(juegos_http, "resolver", resolver)
    db.execute.return_value.one.return_value = (
        ConfiguracionJuego(apuesta_minima=10, apuesta_maxima=500, version_config=1),
        Juego(ruta_servicio="http://juego-prueba:8010"),
    )
    db.scalars.return_value = [ReglaPago(combinacion="7-7-7", multiplicador=50)]

    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "sorteo"
    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "auditar_resultado"
    assert partida.resultado is not None
    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "liquidacion"
    db.scalars.return_value = MagicMock()
    apuesta = Apuesta()
    db.scalars.return_value.one.return_value = apuesta
    await partidas._avanzar(db, partida, usuario)

    assert apuesta.monto_pago == 2500
    assert partida.estado_partida == "cerrada"
    movimiento.assert_awaited_with(usuario, partida.id_partida, "premio", 2500, "127.0.0.1")
    resolver.assert_awaited_once_with("http://juego-prueba:8010", 50, 10, 500, 1, {"7-7-7": 50})
    assert [args.args[0] for args in auditar.await_args_list] == ["apuesta", "resultado_partida"]


async def test_fallo_de_juego_devuelve_apuesta(
    partida: Partida, monkeypatch: pytest.MonkeyPatch
) -> None:
    usuario = uuid4()
    partida.fase_saga = "sorteo"
    movimiento = AsyncMock(
        return_value=juegos_http.SaldoJuego(
            saldo_regular=100,
            saldo_promocional=50,
            apostado_hoy=50,
            limite_apuestas=2000,
        )
    )
    monkeypatch.setattr(juegos_http, "movimiento", movimiento)
    monkeypatch.setattr(juegos_http, "auditar", AsyncMock())
    monkeypatch.setattr(partidas, "_resolver", AsyncMock(side_effect=ErrorServicioExterno("falla")))
    db = _bd()

    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "compensacion"
    await partidas._avanzar(db, partida, usuario)

    assert partida.estado_partida == "anulada"
    movimiento.assert_awaited_once_with(usuario, partida.id_partida, "devolucion", 50, "127.0.0.1")


async def test_debito_rechazado_se_conserva(
    partida: Partida, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        juegos_http, "movimiento", AsyncMock(side_effect=ErrorReglaNegocio("sin saldo"))
    )
    db = _bd()
    db.scalars.return_value.one.return_value = partida
    with pytest.raises(ErrorReglaNegocio, match="sin saldo"):
        await partidas.procesar(db, partida.id_partida, uuid4())
    assert partida.estado_partida == "anulada"


async def test_reutiliza_sesion_vigente_y_cierra_al_vencer() -> None:
    inicio = datetime.now(UTC)
    usuario = uuid4()
    sesion = SesionJuego(
        id_sesion=uuid4(), id_usuario=usuario, estado_sesion="abierta", fecha_inicio=inicio
    )
    db = _bd()
    db.scalar.return_value = sesion
    assert await partidas.iniciar_sesion(db, usuario) is sesion
    sesion.fecha_inicio = inicio - timedelta(minutes=121)
    await partidas.cerrar_sesion(db, usuario, sesion.id_sesion)
    assert sesion.estado_sesion == "cerrada_limite"
    assert sesion.minutos_jugados == 120


async def test_http_distingue_rechazo_de_la_billetera_y_respuesta_incierta(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    estados = iter(
        [
            (422, {"codigo": "SALDO_INSUFICIENTE", "mensaje": "sin saldo"}),
            (503, {"codigo": "AUDITORIA_NO_DISPONIBLE", "mensaje": "crédito revertido"}),
            (502, {}),
        ]
    )

    def responder(_: httpx.Request) -> httpx.Response:
        estado, datos = next(estados)
        return httpx.Response(estado, json=datos)

    async with httpx.AsyncClient(transport=httpx.MockTransport(responder)) as cliente:
        monkeypatch.setattr(juegos_http, "obtener_cliente_http", lambda: cliente)
        usuario, partida = uuid4(), uuid4()
        with pytest.raises(ErrorReglaNegocio, match="sin saldo"):
            await juegos_http.movimiento(usuario, partida, "apuesta", 50, "127.0.0.1")
        with pytest.raises(juegos_http.PremioNoAplicado, match="crédito revertido"):
            await juegos_http.movimiento(usuario, partida, "premio", 100, "127.0.0.1")
        with pytest.raises(ErrorServicioExterno):
            await juegos_http.movimiento(usuario, partida, "premio", 100, "127.0.0.1")
