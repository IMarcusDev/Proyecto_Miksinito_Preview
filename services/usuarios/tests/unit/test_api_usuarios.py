"""API de ms-usuarios con dobles en memoria: registro, activación, sesión y billetera."""

from typing import Any

import httpx
import pytest
from fastapi import FastAPI

from app.api import composicion as c
from app.api.dependencias import obtener_validador
from app.application.seguridad import UsuarioAutenticado
from tests.dobles import (
    AuditoriaEnMemoria,
    BaseEnMemoria,
    CifradorReversible,
    CorreoEnMemoria,
    EmisorSimple,
    HasherSimple,
    IdentidadSimulada,
    Reloj,
    TotpSimple,
)

ANA: dict[str, Any] = {
    "nombres": "Ana",
    "apellidos": "Torres",
    "cedula": "1712345675",
    "fecha_nacimiento": "2006-05-14",
    "correo": "ana@correo.ec",
    "nombre_usuario": "anatorres",
    "contrasena": "Ruleta2026segura",
    "consentimiento_datos": True,
}


class ValidadorDeTokensSimples:
    """Acepta los tokens de ``EmisorSimple``: ``token-<rol>-<id>``."""

    def validar(self, token: str) -> UsuarioAutenticado:
        _, rol, id_usuario = token.split("-", 2)
        return UsuarioAutenticado(id_usuario, rol)  # type: ignore[arg-type]


@pytest.fixture
def base() -> BaseEnMemoria:
    return BaseEnMemoria()


@pytest.fixture
def correo() -> CorreoEnMemoria:
    return CorreoEnMemoria()


@pytest.fixture
def identidad() -> IdentidadSimulada:
    return IdentidadSimulada()


@pytest.fixture(autouse=True)
def dobles(
    app: FastAPI, base: BaseEnMemoria, correo: CorreoEnMemoria, identidad: IdentidadSimulada
) -> None:
    reloj = Reloj()
    sustitutos = {
        c.obtener_unidad: lambda: base.unidad,
        c.obtener_auditoria: AuditoriaEnMemoria,
        c.obtener_cifrador: CifradorReversible,
        c.obtener_correo: lambda: correo,
        c.obtener_identidad: lambda: identidad,
        c.obtener_hasher: HasherSimple,
        c.obtener_emisor: EmisorSimple,
        c.obtener_segundo_factor: TotpSimple,
        c.obtener_reloj: lambda: reloj,
        obtener_validador: ValidadorDeTokensSimples,
    }
    app.dependency_overrides.update(sustitutos)


async def _jugador_activo(cliente: httpx.AsyncClient, correo: CorreoEnMemoria) -> dict[str, str]:
    await cliente.post("/usuarios/registro", json=ANA)
    await cliente.post(
        "/usuarios/activacion",
        json={"correo": ANA["correo"], "codigo": correo.ultimo_codigo(ANA["correo"])},
    )
    sesion = await cliente.post(
        "/usuarios/sesion", json={"correo": ANA["correo"], "contrasena": ANA["contrasena"]}
    )
    return {"Authorization": f"Bearer {sesion.json()['token_acceso']}"}


async def test_pa01_flujo_completo_por_api(
    cliente: httpx.AsyncClient, correo: CorreoEnMemoria
) -> None:
    registro = await cliente.post("/usuarios/registro", json=ANA)
    assert registro.status_code == 201
    assert registro.json()["estado_cuenta"] == "pendiente_activacion"

    activacion = await cliente.post(
        "/usuarios/activacion",
        json={"correo": ANA["correo"], "codigo": correo.ultimo_codigo(ANA["correo"])},
    )
    assert activacion.json() == {
        "estado_cuenta": "activa",
        "saldo_promocional": 150,
        "bono_acreditado": True,
    }

    sesion = await cliente.post(
        "/usuarios/sesion", json={"correo": ANA["correo"], "contrasena": ANA["contrasena"]}
    )
    cuerpo = sesion.json()
    assert cuerpo["usuario"]["rol"] == "jugador"
    assert cuerpo["tipo_token"] == "Bearer"
    assert "segundo_factor_requerido" in cuerpo


async def test_registro_pendiente_si_identidad_no_responde(
    cliente: httpx.AsyncClient, identidad: IdentidadSimulada
) -> None:
    identidad.caido = True

    respuesta = await cliente.post("/usuarios/registro", json=ANA)

    assert respuesta.status_code == 202
    assert respuesta.json()["estado_cuenta"] == "pendiente_verificacion"


@pytest.mark.parametrize(
    ("cambio", "estado_http", "codigo"),
    [
        ({"fecha_nacimiento": "2009-08-15", "cedula": "1723456784"}, 422, "MENOR_DE_EDAD"),
        ({"cedula": "1712345670"}, 422, "CEDULA_DIGITO_VERIFICADOR"),
        ({"consentimiento_datos": False}, 422, "CONSENTIMIENTO_REQUERIDO"),
        ({"correo": "no-es-correo"}, 422, "SOLICITUD_INVALIDA"),
        ({"nombre_usuario": "Con Espacios"}, 422, "SOLICITUD_INVALIDA"),
    ],
)
async def test_pa02_registro_rechazado_con_motivo(
    cliente: httpx.AsyncClient, cambio: dict[str, Any], estado_http: int, codigo: str
) -> None:
    respuesta = await cliente.post("/usuarios/registro", json=ANA | cambio)

    assert respuesta.status_code == estado_http
    assert respuesta.json()["codigo"] == codigo


async def test_pa02_cedula_duplicada_responde_409(cliente: httpx.AsyncClient) -> None:
    await cliente.post("/usuarios/registro", json=ANA)

    respuesta = await cliente.post(
        "/usuarios/registro", json=ANA | {"correo": "otra@c.ec", "nombre_usuario": "otra"}
    )

    assert respuesta.status_code == 409
    assert respuesta.json() == {
        "codigo": "CEDULA_REGISTRADA",
        "mensaje": "Ya existe una cuenta con esta cédula.",
        "regla": "RN-03",
    }


async def test_reenvio_siempre_responde_202(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.post(
        "/usuarios/activacion/reenvio", json={"correo": "nadie@correo.ec"}
    )

    assert respuesta.status_code == 202


async def test_credenciales_invalidas_responden_401(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.post(
        "/usuarios/sesion", json={"correo": "x@y.ec", "contrasena": "Clave123456"}
    )

    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "CREDENCIALES_INVALIDAS"


async def test_segundo_factor_responde_sin_token(
    cliente: httpx.AsyncClient, base: BaseEnMemoria, correo: CorreoEnMemoria
) -> None:
    await _jugador_activo(cliente, correo)
    usuario = next(iter(base.datos.usuarios.values()))
    usuario.segundo_factor = True

    respuesta = await cliente.post(
        "/usuarios/sesion", json={"correo": ANA["correo"], "contrasena": ANA["contrasena"]}
    )

    assert respuesta.json()["segundo_factor_requerido"] is True
    assert respuesta.json()["enrolamiento"]["uri"].startswith("otpauth://")
    assert "token_acceso" not in respuesta.json()


async def test_perfil_renovacion_y_cierre(
    cliente: httpx.AsyncClient, correo: CorreoEnMemoria
) -> None:
    cabecera = await _jugador_activo(cliente, correo)

    perfil = await cliente.get("/usuarios/yo", headers=cabecera)
    renovada = await cliente.post("/usuarios/sesion/renovar", headers=cabecera)
    cierre = await cliente.post("/usuarios/sesion/cierre", headers=cabecera)

    assert perfil.json()["cedula_enmascarada"] == "******5675"
    assert "1712345675" not in perfil.text
    assert renovada.json()["token_acceso"]
    assert cierre.status_code == 204


async def test_pa03_compra_saldo_y_movimientos(
    cliente: httpx.AsyncClient, base: BaseEnMemoria, correo: CorreoEnMemoria
) -> None:
    cabecera = await _jugador_activo(cliente, correo)
    paquetes = (await cliente.get("/billetera/paquetes", headers=cabecera)).json()
    assert [p["precio_simulado"] for p in paquetes] == ["50.00", "100.00", "250.00", "500.00"]
    de_2500 = next(p["id_paquete"] for p in paquetes if p["cantidad_fichas"] == 2500)

    compra = await cliente.post(
        "/billetera/compras", json={"id_paquete": de_2500}, headers=cabecera
    )
    saldo = await cliente.get("/billetera/saldo", headers=cabecera)
    movimientos = await cliente.get("/billetera/movimientos", headers=cabecera)

    assert compra.status_code == 201
    assert compra.json()["valor_simulado"] == "250.00"
    assert compra.json()["saldo"]["saldo_regular"] == 2500
    assert saldo.json()["saldo_total"] == 2650
    assert (saldo.json()["compras_hoy"], saldo.json()["limite_compras"]) == (1, 3)
    assert [m["tipo_transaccion"] for m in movimientos.json()["movimientos"]] == ["compra", "bono"]


async def test_pa03_cuarta_compra_responde_422_con_la_regla(
    cliente: httpx.AsyncClient, correo: CorreoEnMemoria
) -> None:
    cabecera = await _jugador_activo(cliente, correo)
    paquetes = (await cliente.get("/billetera/paquetes", headers=cabecera)).json()
    cuerpo = {"id_paquete": paquetes[0]["id_paquete"]}
    for _ in range(3):
        await cliente.post("/billetera/compras", json=cuerpo, headers=cabecera)

    respuesta = await cliente.post("/billetera/compras", json=cuerpo, headers=cabecera)

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "LIMITE_COMPRAS_ALCANZADO"
    assert respuesta.json()["regla"] == "RN-09"


async def test_la_billetera_es_solo_del_jugador(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.get(
        "/billetera/saldo",
        headers={
            "Authorization": "Bearer token-administrador-00000000-0000-0000-0000-000000000001"
        },
    )

    assert respuesta.status_code == 403


async def test_un_visitante_no_compra(cliente: httpx.AsyncClient) -> None:
    respuesta = await cliente.post("/billetera/compras", json={"id_paquete": "x"})

    assert respuesta.status_code == 401
