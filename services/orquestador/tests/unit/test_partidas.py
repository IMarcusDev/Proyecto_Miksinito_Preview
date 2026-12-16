"""Pruebas de transición y fallos parciales de la saga HU-06."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import httpx
import pytest
from fastapi import Request

from app.api import estadisticas, juegos
from app.application import partidas
from app.application.seguridad import UsuarioAutenticado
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


@pytest.fixture(autouse=True)
def limites_personales(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(juegos_http, "registrar_evento", AsyncMock())
    monkeypatch.setattr(
        juegos_http,
        "limites_sesion",
        AsyncMock(return_value=juegos_http.LimitesSesion(minutos=120, en_pausa=False)),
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


async def test_configuracion_publica_version_con_la_tabla_de_pagos(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db = _bd()
    id_juego = uuid4()
    db.get.return_value = Juego(id_juego=id_juego, tipo_juego="mesa", habilitado=True)
    previa = ConfiguracionJuego(
        version_config=1, apuesta_minima=5, apuesta_maxima=400, vigente=True
    )
    db.scalar.return_value = previa
    db.scalars.return_value = [ReglaPago(combinacion="pleno", multiplicador=Decimal("36"))]
    db.flush = AsyncMock()
    auditoria = AsyncMock()
    monkeypatch.setattr(juegos_http, "registrar_evento", auditoria)
    admin = UsuarioAutenticado(str(uuid4()), "administrador")
    peticion = Request({"type": "http", "client": ("127.0.0.1", 1234)})
    config = juegos.ConfiguracionEntrada(
        version=1,
        habilitado=False,
        apuesta_minima=10,
        apuesta_maxima=500,
        pagos={"pleno": Decimal("35")},
    )
    assert await juegos.configurar(id_juego, config, admin, db, peticion) == {"version": 2}
    assert previa.vigente is False
    nueva = db.add.call_args.args[0]
    assert (nueva.version_config, nueva.apuesta_maxima, nueva.vigente) == (2, 500, True)
    regla = db.add_all.call_args.args[0][0]
    assert (regla.id_configuracion, regla.multiplicador) == (nueva.id_configuracion, 35)
    assert auditoria.await_args.args[-1]["pagos"] == {"pleno": "36"}


async def test_configuracion_rechaza_minimo_igual_y_tabla_incompleta() -> None:
    db = _bd()
    id_juego = uuid4()
    admin = UsuarioAutenticado(str(uuid4()), "administrador")
    peticion = Request({"type": "http"})
    datos = juegos.ConfiguracionEntrada(
        version=1,
        habilitado=True,
        apuesta_minima=10,
        apuesta_maxima=10,
        pagos={},
    )
    with pytest.raises(ErrorReglaNegocio, match="mínima"):
        await juegos.configurar(id_juego, datos, admin, db, peticion)
    db.get.return_value = Juego(tipo_juego="mesa")
    db.scalar.return_value = ConfiguracionJuego(version_config=1)
    db.scalars.return_value = [ReglaPago(combinacion="pleno", multiplicador=Decimal("36"))]
    datos.apuesta_maxima = 500
    with pytest.raises(ErrorReglaNegocio, match="combinaciones"):
        await juegos.configurar(id_juego, datos, admin, db, peticion)
    db.add.assert_not_called()


async def test_canje_llama_a_la_billetera_solo_sin_partidas(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db = _bd()
    usuario, id_canje = uuid4(), uuid4()
    credencial = UsuarioAutenticado(str(usuario), "jugador")
    solicitud = Request({"type": "http", "client": ("127.0.0.1", 1234)})
    datos = juegos.CanjeEntrada(id_canje=id_canje, cantidad_fichas=100)
    ahora = datetime.now(UTC)
    post = AsyncMock(
        return_value=httpx.Response(
            201,
            request=httpx.Request("POST", "http://usuarios.local"),
            json={
                "id_transaccion": str(id_canje),
                "cantidad_fichas": 100,
                "valor_simulado": "10.00",
                "saldo_regular": 400,
                "fecha_transaccion": ahora.isoformat(),
            },
        )
    )
    monkeypatch.setattr(juegos_http, "_post", post)
    db.scalar.return_value = uuid4()
    with pytest.raises(ErrorReglaNegocio, match="Termina tu partida"):
        await juegos.canjear(datos, credencial, db, solicitud)
    post.assert_not_awaited()
    db.scalar.return_value = None
    respuesta = await juegos.canjear(datos, credencial, db, solicitud)
    assert respuesta.id_transaccion == id_canje
    assert respuesta.saldo_regular == 400
    assert post.await_args.args[1]["id_usuario"] == str(usuario)
    post.return_value = httpx.Response(422, json={"codigo": "CANJE_INVALIDO", "mensaje": "Saldo"})
    with pytest.raises(ErrorReglaNegocio, match="Saldo"):
        await juegos.canjear(datos, credencial, db, solicitud)


async def test_estadisticas_conserva_los_totales_por_juego_y_dia() -> None:
    ahora = datetime.now(UTC)
    db = _bd()
    db.execute.return_value = [(ahora.date(), "Ruleta europea", 10, 500, 450)]
    datos = await estadisticas.estadisticas(ahora - timedelta(days=1), ahora, db)
    assert (datos[0].fecha, datos[0].partidas, datos[0].apostadas, datos[0].pagadas) == (
        ahora.date(),
        10,
        500,
        450,
    )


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
    monkeypatch.setattr(juegos_http, "auditar_apuesta_y_resultado", auditar)
    monkeypatch.setattr(juegos_http, "resolver", resolver)
    db.execute.return_value.one.return_value = (
        ConfiguracionJuego(apuesta_minima=10, apuesta_maxima=500, version_config=1),
        Juego(ruta_servicio="http://juego-prueba:8010"),
    )
    db.scalars.return_value = [ReglaPago(combinacion="7-7-7", multiplicador=50)]

    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "sorteo"
    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "auditar_en_lote"
    assert partida.resultado is not None
    await partidas._avanzar(db, partida, usuario)
    assert partida.fase_saga == "liquidacion"
    apuesta = Apuesta()
    db.scalars.return_value = [apuesta]
    await partidas._avanzar(db, partida, usuario)

    assert apuesta.monto_pago == 2500
    assert partida.estado_partida == "cerrada"
    movimiento.assert_awaited_with(usuario, partida.id_partida, "premio", 2500, "127.0.0.1")
    resolver.assert_awaited_once_with("http://juego-prueba:8010", 50, 10, 500, 1, {"7-7-7": 50})
    auditar.assert_awaited_once_with(
        usuario, partida.id_partida, "127.0.0.1", 50, {"resultado": ["7"] * 3, "premio": 2500}
    )


async def test_sorteo_reutiliza_la_configuracion_validada_al_registrar(
    partida: Partida, monkeypatch: pytest.MonkeyPatch
) -> None:
    db = _bd()
    resolver = AsyncMock(return_value=juegos_http.ResultadoJuego(resultado=["A"] * 3, premio=500))
    monkeypatch.setattr(juegos_http, "resolver", resolver)
    config = ConfiguracionJuego(apuesta_minima=10, apuesta_maxima=500, version_config=2)
    juego = Juego(tipo_juego="maquina", ruta_servicio="http://motor:8003")

    await partidas._resolver(db, partida, (config, juego, {"A-A-A": 10}))

    resolver.assert_awaited_once_with("http://motor:8003", 50, 10, 500, 2, {"A-A-A": 10})
    db.execute.assert_not_awaited()
    db.scalars.assert_not_awaited()


async def test_cierra_una_partida_sin_premio_al_confirmar_su_auditoria(
    partida: Partida, monkeypatch: pytest.MonkeyPatch
) -> None:
    partida.fase_saga = "auditar_resultado"
    partida.resultado = '["A", "K", "J"]'
    auditar = AsyncMock()
    monkeypatch.setattr(juegos_http, "auditar", auditar)
    db = _bd()
    usuario = uuid4()

    await partidas._avanzar(db, partida, usuario)

    auditar.assert_awaited_once_with(
        "resultado_partida",
        usuario,
        partida.id_partida,
        "127.0.0.1",
        {"resultado": ["A", "K", "J"], "premio": 0},
    )
    assert partida.estado_partida == "cerrada"
    assert partida.fase_saga == "terminada"
    db.scalars.assert_not_awaited()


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


async def test_la_apuesta_se_compensa_antes_de_pagar_si_falla_el_lote_de_auditoria(
    partida: Partida, monkeypatch: pytest.MonkeyPatch
) -> None:
    partida.fase_saga = "auditar_en_lote"
    partida.monto_premio = 2500
    movimiento = AsyncMock()
    monkeypatch.setattr(juegos_http, "movimiento", movimiento)
    monkeypatch.setattr(
        juegos_http,
        "auditar_apuesta_y_resultado",
        AsyncMock(side_effect=ErrorServicioExterno("falla")),
    )

    await partidas._avanzar(_bd(), partida, uuid4())

    movimiento.assert_not_awaited()
    assert partida.fase_saga == "compensacion"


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
    assert await partidas.iniciar_sesion(db, usuario, timedelta(minutes=120)) is sesion
    sesion.fecha_inicio = inicio - timedelta(minutes=121)
    await partidas.cerrar_sesion(db, usuario, sesion.id_sesion)
    assert sesion.estado_sesion == "cerrada_limite"
    assert sesion.minutos_jugados == 120


async def test_ruleta_valida_antes_de_registrar_y_conserva_las_lineas(
    partida: Partida,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db = _bd()
    usuario, juego_id = uuid4(), uuid4()
    sesion = SesionJuego(
        id_sesion=partida.id_sesion, estado_sesion="abierta", fecha_inicio=datetime.now(UTC)
    )
    config = ConfiguracionJuego(
        id_configuracion=partida.id_configuracion,
        id_juego=juego_id,
        apuesta_minima=20,
        apuesta_maxima=1000,
        version_config=1,
    )
    juego = Juego(tipo_juego="mesa", ruta_servicio="http://ruleta:8004")
    db.scalar.side_effect = [sesion, partida.id_partida]
    db.get.return_value = None
    db.execute.return_value.all.return_value = [
        (config, juego, ReglaPago(combinacion="pleno", multiplicador=36))
    ]
    validar = AsyncMock()
    monkeypatch.setattr(juegos_http, "validar_apuestas", validar)
    monkeypatch.setattr(partidas, "procesar", AsyncMock(return_value=partida))
    lineas = [juegos_http.LineaApuesta(tipo="pleno", seleccion="17", monto=50)]
    assert (
        await partidas.registrar_apuesta(
            db,
            usuario,
            sesion.id_sesion,
            juego_id,
            partida.id_partida,
            50,
            "127.0.0.1",
            lineas,
        )
        is partida
    )
    validar.assert_awaited_once_with("http://ruleta:8004", 50, 20, 1000, 1, {"pleno": 36}, lineas)
    filas = db.add_all.call_args.args[0]
    assert [(a.tipo_apuesta, a.seleccion, a.monto_apuesta) for a in filas] == [("pleno", "17", 50)]

    db.execute.return_value.one.return_value = (config, juego)
    db.scalars.side_effect = [[ReglaPago(combinacion="pleno", multiplicador=36)], filas]
    mock_resultado = juegos_http.ResultadoJuego(
        resultado=["17", "negro"], premio=1800, pagos_apuestas=[1800]
    )
    monkeypatch.setattr(juegos_http, "resolver", AsyncMock(return_value=mock_resultado))
    assert await partidas._resolver(db, partida) is mock_resultado
    assert filas[0].monto_pago == 1800


async def test_blackjack_accion_repetida_publica_solo_la_mano_visible(
    partida: Partida,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    usuario = uuid4()
    db = _bd()
    partida.fase_saga, partida.revision_mano = "esperar_accion", 0
    partida.mano_privada = {"mazo": ["A♣"], "banca": ["6♥", "7♥"]}
    sesion = SesionJuego(estado_sesion="abierta", fecha_inicio=datetime.now(UTC))
    db.execute.return_value.one_or_none.return_value = (partida, sesion)
    db.execute.return_value.one.return_value = (
        ConfiguracionJuego(apuesta_minima=25, apuesta_maxima=800, version_config=1),
        Juego(tipo_juego="cartas", ruta_servicio="http://blackjack:8005"),
    )
    db.scalars.return_value = [ReglaPago(combinacion="natural", multiplicador=2.5)]
    respuesta = juegos_http.ResultadoBlackjack(
        estado={"mazo": [], "banca": ["6♥", "7♥"]},
        vista=juegos_http.VistaBlackjack(
            jugador=["5♠", "4♣", "A♣"],
            banca=["6♥"],
            puntos_jugador=20,
            puntos_banca=None,
            desenlace="en_curso",
        ),
        premio=0,
    )
    motor = AsyncMock(return_value=respuesta)
    monkeypatch.setattr(juegos_http, "blackjack", motor)
    monkeypatch.setattr(partidas, "procesar", AsyncMock(return_value=partida))
    entrada = juegos.AccionBlackjackEntrada(accion="pedir", revision=0)
    jugador = UsuarioAutenticado(id_usuario=str(usuario), rol="jugador")
    primera = await juegos.actuar_blackjack(partida.id_partida, entrada, jugador, db)
    repetida = await juegos.actuar_blackjack(partida.id_partida, entrada, jugador, db)
    assert primera == repetida
    assert primera.revision_mano == 1
    assert primera.mano is not None
    assert primera.mano.banca == ["6♥"]
    assert "mazo" not in primera.model_dump_json()
    assert "7♥" not in primera.model_dump_json()
    motor.assert_awaited_once()

    abandono = juegos.AccionBlackjackEntrada(accion="abandonar", revision=1)
    await juegos.actuar_blackjack(partida.id_partida, abandono, jugador, db)
    assert partida.fase_saga == "compensacion"


async def test_adaptadores_de_ruleta_y_blackjack(monkeypatch: pytest.MonkeyPatch) -> None:
    respuestas = iter(
        [
            httpx.Response(204),
            httpx.Response(422, json={"codigo": "REGLA", "mensaje": "selección inválida"}),
            httpx.Response(
                200, json={"resultado": ["0", "verde"], "premio": 0, "pagos_apuestas": [0]}
            ),
            httpx.Response(
                200,
                json={
                    "estado": {},
                    "vista": {
                        "jugador": ["7♣", "K♠"],
                        "banca": ["3♦"],
                        "puntos_jugador": 17,
                        "puntos_banca": None,
                        "desenlace": "en_curso",
                    },
                    "premio": 0,
                },
            ),
        ]
    )
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _: next(respuestas))
    ) as cliente:
        monkeypatch.setattr(juegos_http, "obtener_cliente_http", lambda: cliente)
        linea = juegos_http.LineaApuesta(tipo="pleno", seleccion="17", monto=50)
        await juegos_http.validar_apuestas(
            "http://ruleta:8004", 50, 20, 1000, 1, {"pleno": 36}, [linea]
        )
        with pytest.raises(ErrorReglaNegocio, match="selección inválida"):
            await juegos_http.validar_apuestas(
                "http://ruleta:8004", 50, 20, 1000, 1, {"pleno": 36}, [linea]
            )
        r = await juegos_http.resolver(
            "http://ruleta:8004", 50, 20, 1000, 1, {"pleno": 36}, apuestas=[linea]
        )
        assert r.pagos_apuestas == [0]
        b = await juegos_http.blackjack(
            "http://blackjack:8005", 50, 25, 800, 1, {"natural": "2.50"}
        )
        assert b.vista.puntos_banca is None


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
