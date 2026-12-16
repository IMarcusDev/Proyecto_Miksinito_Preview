"""API de IAuditoria: registro interno, consulta y verificación (CP-14, CP-R05, RN-21)."""

import uuid

import httpx
import pytest
from fastapi import FastAPI

from app.api.dependencias import obtener_validador
from app.api.eventos import obtener_repositorio
from app.infrastructure.configuracion import obtener_configuracion
from tests.dobles import RepositorioEnMemoria, ValidadorPorNombre

TOKEN_SERVICIO = "token-interno-de-prueba"
INTERNO = {"X-Token-Servicio": TOKEN_SERVICIO}
EVENTO = {
    "tipo_evento": "compra_fichas",
    "descripcion_evento": "Compra de 2500 fichas",
    "ip_origen": "192.168.1.20",
    "id_usuario": str(uuid.UUID(int=99)),
    "datos_nuevos": {"monto_fichas": 2500, "valor_simulado": "250.00"},
}


def _como(usuario: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {usuario}"}


@pytest.fixture
def repositorio() -> RepositorioEnMemoria:
    return RepositorioEnMemoria()


@pytest.fixture(autouse=True)
def configurar(
    app: FastAPI, repositorio: RepositorioEnMemoria, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TOKEN_SERVICIO", TOKEN_SERVICIO)
    obtener_configuracion.cache_clear()
    app.dependency_overrides[obtener_repositorio] = lambda: repositorio
    app.dependency_overrides[obtener_validador] = ValidadorPorNombre


async def test_cp14_un_servicio_interno_registra_el_evento(
    cliente: httpx.AsyncClient, repositorio: RepositorioEnMemoria
) -> None:
    respuesta = await cliente.post("/auditoria/eventos", json=EVENTO, headers=INTERNO)

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["tipo_evento"] == "compra_fichas"
    assert cuerpo["ip_origen"] == "192.168.1.20"
    assert len(repositorio.eventos) == 1


async def test_sin_token_de_servicio_no_se_registran_eventos(
    cliente: httpx.AsyncClient, repositorio: RepositorioEnMemoria
) -> None:
    respuesta = await cliente.post("/auditoria/eventos", json=EVENTO, headers=_como("jugador"))

    assert respuesta.status_code == 403
    assert [evento.tipo_evento for evento in repositorio.eventos] == ["intento_no_autorizado"]


async def test_el_lote_valida_todos_los_eventos_antes_de_registrarlos(
    cliente: httpx.AsyncClient, repositorio: RepositorioEnMemoria
) -> None:
    resultado = EVENTO | {"tipo_evento": "resultado_partida"}
    respuesta = await cliente.post(
        "/auditoria/eventos/lote",
        json=[EVENTO, resultado | {"tipo_evento": "desconocido"}],
        headers=INTERNO,
    )
    assert respuesta.status_code == 422
    assert not repositorio.eventos
    respuesta = await cliente.post(
        "/auditoria/eventos/lote", json=[EVENTO, resultado], headers=INTERNO
    )
    assert respuesta.status_code == 204
    assert repositorio.eventos[1].hash_anterior == repositorio.eventos[0].hash_evento


async def test_ip_invalida_se_rechaza(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.post(
        "/auditoria/eventos", json=EVENTO | {"ip_origen": "no-es-ip"}, headers=INTERNO
    )

    assert respuesta.status_code == 422


async def test_el_auditor_consulta_la_bitacora(cliente: httpx.AsyncClient) -> None:
    await cliente.post("/auditoria/eventos", json=EVENTO, headers=INTERNO)

    respuesta = await cliente.get(
        "/auditoria/eventos",
        params={"id_usuario": EVENTO["id_usuario"], "tamano": 10},
        headers=_como("auditor"),
    )

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 1
    assert cuerpo["eventos"][0]["descripcion_evento"] == "Compra de 2500 fichas"


@pytest.mark.parametrize("rol", ["admin", "jugador"])
async def test_rn21_otro_rol_no_consulta_y_el_intento_se_audita(
    cliente: httpx.AsyncClient, repositorio: RepositorioEnMemoria, rol: str
) -> None:
    respuesta = await cliente.get("/auditoria/eventos", headers=_como(rol))

    assert respuesta.status_code == 403
    assert respuesta.json()["regla"] == "RN-21"
    assert repositorio.eventos[-1].tipo_evento == "intento_no_autorizado"


async def test_sin_sesion_no_se_consulta(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get("/auditoria/eventos")

    assert respuesta.status_code == 401


@pytest.mark.parametrize("metodo", ["PUT", "PATCH", "DELETE"])
async def test_cpr05_no_existe_operacion_para_modificar_eventos(
    cliente: httpx.AsyncClient, metodo: str
) -> None:
    respuesta = await cliente.request(
        metodo, f"/auditoria/eventos/{uuid.uuid4()}", headers=_como("auditor")
    )

    assert respuesta.status_code == 403


async def test_el_auditor_verifica_la_cadena(
    cliente: httpx.AsyncClient, repositorio: RepositorioEnMemoria
) -> None:
    for _ in range(3):
        await cliente.post("/auditoria/eventos", json=EVENTO, headers=INTERNO)
    repositorio.alterar(0, descripcion_evento="alterado")

    respuesta = await cliente.get("/auditoria/verificacion", headers=_como("auditor"))

    assert respuesta.status_code == 200
    assert respuesta.json()["integra"] is False
    assert respuesta.json()["id_primer_evento_alterado"] == str(repositorio.eventos[0].id_evento)
