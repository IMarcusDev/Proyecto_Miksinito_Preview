import json
from collections import Counter
from pathlib import Path

import httpx
import pytest
from jsonschema import Draft202012Validator

from app.domain import rueda
from app.infrastructure.configuracion import obtener_configuracion

CONTRATOS = Path(__file__).resolve().parents[4] / "contracts" / "juego"
ENTRADA = Draft202012Validator(
    json.loads((CONTRATOS / "resolver_apuesta.schema.json").read_text(encoding="utf-8"))
)
SALIDA = Draft202012Validator(
    json.loads((CONTRATOS / "resultado_apuesta.schema.json").read_text(encoding="utf-8"))
)


@pytest.mark.parametrize(
    ("numero", "resultado", "premio", "detalle"),
    [
        (17, ["17", "negro"], 1000, [900, 100]),
        (0, ["0", "verde"], 0, [0, 0]),
    ],
)
async def test_ijuego_liquida_cada_apuesta(
    cliente: httpx.AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
    numero: int,
    resultado: list[str],
    premio: int,
    detalle: list[int],
) -> None:
    monkeypatch.setenv("TOKEN_SERVICIO", "token-local-de-pruebas")
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(rueda, "girar", lambda: numero)
    datos = {
        "monto": 75,
        "minimo": 20,
        "maximo": 1000,
        "version": 1,
        "pagos": {"pleno": 36, "rojo_negro": 2},
        "apuestas": [
            {"tipo": "pleno", "seleccion": "17", "monto": 25},
            {"tipo": "rojo_negro", "seleccion": "negro", "monto": 50},
        ],
    }
    cabeceras = {"X-Token-Servicio": "token-local-de-pruebas"}
    ENTRADA.validate(datos)
    ruta = "/interno/juego"
    assert (await cliente.post(f"{ruta}/resolver", json=datos)).status_code == 403
    validacion = await cliente.post(f"{ruta}/validar", json=datos, headers=cabeceras)
    assert validacion.status_code == 204
    falsa = await cliente.post(f"{ruta}/validar", json=datos | {"monto": 76}, headers=cabeceras)
    assert falsa.status_code == 422
    res = await cliente.post(f"{ruta}/resolver", json=datos, headers=cabeceras)
    assert res.status_code == 200
    assert res.json() == {"resultado": resultado, "premio": premio, "pagos_apuestas": detalle}
    SALIDA.validate(res.json())


def test_cp09_frecuencia_y_coberturas() -> None:
    cuentas = Counter(rueda.girar() for _ in range(18_500))
    assert cuentas.keys() == set(range(37))
    assert sum((n - 500) ** 2 / 500 for n in cuentas.values()) < 95
    for tipo, coberturas in rueda.COBERTURAS.items():
        if tipo != "pleno":
            assert all(0 not in seleccion for seleccion in coberturas.values())
    assert rueda.COBERTURAS["pleno"]["0"] == {0}
