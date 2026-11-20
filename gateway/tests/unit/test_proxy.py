"""Pruebas del reenvío por el gateway con un transporte HTTP simulado."""

import json
from collections.abc import Callable

import httpx
import pytest
from fastapi import FastAPI

from app.api.dependencias import obtener_validador
from app.api.proxy import obtener_enrutador, obtener_reenviador
from app.application.enrutamiento import Enrutador, RutaPublica
from app.application.seguridad import UsuarioAutenticado
from app.domain.errores import ErrorNoAutenticado
from app.infrastructure.limite_tasa import LimitadorTasa, obtener_limitador
from app.infrastructure.proxy import ReenviadorHttp

URLS = {
    "ms-usuarios": "http://ms-usuarios:8001",
    "ms-orquestador": "http://ms-orquestador:8002",
    "ms-auditoria": "http://ms-auditoria:8006",
    "ms-estadisticas": "http://ms-estadisticas:8007",
}
TOKEN_VALIDO = "token-valido"


class ValidadorFalso:
    def validar(self, token: str) -> UsuarioAutenticado:
        if token != TOKEN_VALIDO:
            raise ErrorNoAutenticado("Token inválido.", codigo="TOKEN_INVALIDO")
        return UsuarioAutenticado("u-1", "jugador")


class ServicioFalso:
    """Registra las solicitudes recibidas y responde según ``manejador``."""

    def __init__(self, manejador: Callable[[httpx.Request], httpx.Response] | None = None):
        self.recibidas: list[httpx.Request] = []
        self._manejador = manejador or (
            lambda _: httpx.Response(201, json={"ok": True}, headers={"X-Servicio": "falso"})
        )

    def __call__(self, solicitud: httpx.Request) -> httpx.Response:
        self.recibidas.append(solicitud)
        return self._manejador(solicitud)


@pytest.fixture
def servicio() -> ServicioFalso:
    return ServicioFalso()


@pytest.fixture
def limitador() -> LimitadorTasa:
    return LimitadorTasa(1000)


@pytest.fixture(autouse=True)
def gateway(app: FastAPI, servicio: ServicioFalso, limitador: LimitadorTasa) -> FastAPI:
    cliente = httpx.AsyncClient(transport=httpx.MockTransport(servicio))
    publicas = [RutaPublica("GET", r"/api/usuarios/publica")]
    app.dependency_overrides[obtener_reenviador] = lambda: ReenviadorHttp(cliente)
    app.dependency_overrides[obtener_enrutador] = lambda: Enrutador(URLS, publicas=publicas)
    app.dependency_overrides[obtener_validador] = ValidadorFalso
    app.dependency_overrides[obtener_limitador] = lambda: limitador
    return app


def _autorizado(**extra: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {TOKEN_VALIDO}", **extra}


async def test_reenvia_metodo_ruta_consulta_y_cuerpo(
    cliente: httpx.AsyncClient, servicio: ServicioFalso
) -> None:
    respuesta = await cliente.post(
        "/api/billetera/compras?origen=lobby",
        json={"id_paquete": "p-1"},
        headers=_autorizado(**{"X-Request-ID": "solicitud-1234"}),
    )

    assert respuesta.status_code == 201
    assert respuesta.json() == {"ok": True}
    assert respuesta.headers["X-Servicio"] == "falso"
    enviada = servicio.recibidas[0]
    assert enviada.method == "POST"
    assert str(enviada.url) == "http://ms-usuarios:8001/billetera/compras?origen=lobby"
    assert json.loads(enviada.content) == {"id_paquete": "p-1"}
    assert enviada.headers["Authorization"] == f"Bearer {TOKEN_VALIDO}"
    assert enviada.headers["X-Request-ID"] == "solicitud-1234"
    assert enviada.headers["X-Forwarded-For"]


async def test_reenvia_la_raiz_de_un_prefijo(
    cliente: httpx.AsyncClient, servicio: ServicioFalso
) -> None:
    await cliente.get("/api/juegos", headers=_autorizado())

    assert str(servicio.recibidas[0].url) == "http://ms-orquestador:8002/juegos"


async def test_elimina_el_token_interno_enviado_por_el_navegador(
    cliente: httpx.AsyncClient, servicio: ServicioFalso
) -> None:
    await cliente.get("/api/juegos/x", headers=_autorizado(**{"X-Token-Servicio": "falsificado"}))

    assert "X-Token-Servicio" not in servicio.recibidas[0].headers


async def test_ruta_privada_sin_token_responde_401(
    cliente: httpx.AsyncClient, servicio: ServicioFalso
) -> None:
    respuesta = await cliente.get("/api/billetera/saldo")

    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "NO_AUTENTICADO"
    assert servicio.recibidas == []


async def test_ruta_privada_con_token_invalido_responde_401(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get(
        "/api/billetera/saldo", headers={"Authorization": "Bearer manipulado"}
    )

    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "TOKEN_INVALIDO"


async def test_ruta_publica_no_exige_token(
    cliente: httpx.AsyncClient, servicio: ServicioFalso
) -> None:
    respuesta = await cliente.get("/api/usuarios/publica")

    assert respuesta.status_code == 201
    assert len(servicio.recibidas) == 1


async def test_prefijo_desconocido_responde_404(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/api/ruleta/girar", headers=_autorizado())

    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "RUTA_NO_ENCONTRADA"


@pytest.mark.parametrize(
    ("excepcion", "codigo"),
    [
        (httpx.ConnectError("rechazada"), "SERVICIO_NO_DISPONIBLE"),
        (httpx.ReadTimeout("lento"), "TIEMPO_AGOTADO"),
    ],
)
async def test_servicio_inaccesible_responde_503(
    app: FastAPI, cliente: httpx.AsyncClient, excepcion: Exception, codigo: str
) -> None:
    def fallar(_: httpx.Request) -> httpx.Response:
        raise excepcion

    cliente_caido = httpx.AsyncClient(transport=httpx.MockTransport(fallar))
    app.dependency_overrides[obtener_reenviador] = lambda: ReenviadorHttp(cliente_caido)

    respuesta = await cliente.get("/api/juegos/x", headers=_autorizado())

    assert respuesta.status_code == 503
    assert respuesta.json()["codigo"] == codigo


async def test_supera_el_limite_de_tasa_responde_429(
    app: FastAPI, cliente: httpx.AsyncClient
) -> None:
    app.dependency_overrides[obtener_limitador] = lambda: limitador_estricto
    limitador_estricto = LimitadorTasa(1)

    primera = await cliente.get("/api/juegos/x", headers=_autorizado())
    segunda = await cliente.get("/api/juegos/x", headers=_autorizado())

    assert primera.status_code == 201
    assert segunda.status_code == 429
    assert segunda.json()["codigo"] == "DEMASIADAS_SOLICITUDES"
    assert int(segunda.headers["Retry-After"]) > 0


async def test_cors_permite_el_origen_de_la_spa(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.options(
        "/api/billetera/saldo",
        headers={"Origin": "https://localhost", "Access-Control-Request-Method": "GET"},
    )

    assert respuesta.status_code == 200
    assert respuesta.headers["access-control-allow-origin"] == "https://localhost"


async def test_cors_rechaza_origenes_desconocidos(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.options(
        "/api/billetera/saldo",
        headers={"Origin": "https://sitio-malicioso.com", "Access-Control-Request-Method": "GET"},
    )

    assert "access-control-allow-origin" not in respuesta.headers


async def test_descarta_cabeceras_de_reenvio_falsificadas(
    cliente: httpx.AsyncClient, servicio: ServicioFalso
) -> None:
    await cliente.get("/api/juegos/x", headers=_autorizado(**{"X-Forwarded-For": "1.2.3.4"}))

    assert servicio.recibidas[0].headers["X-Forwarded-For"] != "1.2.3.4"
