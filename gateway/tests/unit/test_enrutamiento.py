"""Pruebas de la tabla de enrutamiento del gateway."""

import pytest

from app.application.enrutamiento import Enrutador, RutaPublica
from app.domain.errores import ErrorNoEncontrado

URLS = {
    "ms-usuarios": "http://ms-usuarios:8001/",
    "ms-orquestador": "http://ms-orquestador:8002",
    "ms-auditoria": "http://ms-auditoria:8006",
    "ms-estadisticas": "http://ms-estadisticas:8007",
}


@pytest.mark.parametrize(
    ("prefijo", "resto", "servicio", "url"),
    [
        ("usuarios", "registro", "ms-usuarios", "http://ms-usuarios:8001/usuarios/registro"),
        ("billetera", "saldo", "ms-usuarios", "http://ms-usuarios:8001/billetera/saldo"),
        ("juegos", "", "ms-orquestador", "http://ms-orquestador:8002/juegos"),
        ("auditoria", "eventos", "ms-auditoria", "http://ms-auditoria:8006/auditoria/eventos"),
        (
            "estadisticas",
            "resumen",
            "ms-estadisticas",
            "http://ms-estadisticas:8007/estadisticas/resumen",
        ),
    ],
)
def test_cada_prefijo_se_enruta_a_su_servicio(
    prefijo: str, resto: str, servicio: str, url: str
) -> None:
    destino = Enrutador(URLS).resolver(prefijo, resto)

    assert destino.servicio == servicio
    assert destino.url == url


def test_prefijo_desconocido_no_se_enruta() -> None:
    with pytest.raises(ErrorNoEncontrado) as error:
        Enrutador(URLS).resolver("tragamonedas", "girar")

    assert error.value.codigo == "RUTA_NO_ENCONTRADA"


def test_servicio_sin_url_configurada_no_se_enruta() -> None:
    with pytest.raises(ErrorNoEncontrado):
        Enrutador({"ms-usuarios": "http://u"}).resolver("juegos", "")


def test_las_rutas_son_privadas_por_defecto() -> None:
    assert not Enrutador(URLS).es_publica("POST", "/api/usuarios/registro")


def test_ruta_publica_coincide_por_metodo_y_patron() -> None:
    enrutador = Enrutador(URLS, publicas=[RutaPublica("POST", r"/api/usuarios/registro")])

    assert enrutador.es_publica("post", "/api/usuarios/registro")
    assert not enrutador.es_publica("GET", "/api/usuarios/registro")
    assert not enrutador.es_publica("POST", "/api/usuarios/registro/otro")
