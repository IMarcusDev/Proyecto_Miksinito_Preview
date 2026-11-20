"""RN-20 / RNF-05: bitácora encadenada, registro, consulta y verificación."""

import uuid
from datetime import UTC, datetime

import pytest

from app.application.bitacora import (
    ConsultarBitacora,
    FiltroEventos,
    NuevoEvento,
    RegistrarEvento,
    VerificarCadena,
)
from app.domain.bitacora import HASH_GENESIS, hash_de, serializar_datos, verificar_cadena
from app.domain.catalogo import NOMBRES_EVENTO, TIPOS_EVENTO
from app.domain.errores import ErrorValidacion
from tests.dobles import AUDITOR, RepositorioEnMemoria

ID_JUGADOR = uuid.UUID(int=99)


def _compra(monto: int = 2500) -> NuevoEvento:
    return NuevoEvento(
        tipo_evento="compra_fichas",
        descripcion_evento=f"Compra de {monto} fichas",
        ip_origen="10.0.0.5",
        id_usuario=ID_JUGADOR,
        datos_anteriores={"saldo_regular": 12500},
        datos_nuevos={"saldo_regular": 12500 + monto, "valor_simulado": "250.00"},
    )


@pytest.fixture
def repositorio() -> RepositorioEnMemoria:
    return RepositorioEnMemoria()


@pytest.fixture
def registrar(repositorio: RepositorioEnMemoria) -> RegistrarEvento:
    return RegistrarEvento(repositorio, reloj=lambda: datetime(2026, 11, 20, 15, 0, tzinfo=UTC))


async def test_rn20_el_primer_evento_se_encadena_al_genesis(registrar: RegistrarEvento) -> None:
    evento = await registrar.ejecutar(_compra())

    assert evento.hash_anterior == HASH_GENESIS
    assert evento.hash_evento == hash_de(evento)
    assert len(evento.hash_evento) == 64


async def test_rn20_cada_evento_guarda_el_hash_del_anterior(
    registrar: RegistrarEvento,
) -> None:
    primero = await registrar.ejecutar(_compra())
    segundo = await registrar.ejecutar(_compra(500))

    assert segundo.hash_anterior == primero.hash_evento


async def test_rf14_el_evento_guarda_usuario_fecha_ip_y_detalle(
    registrar: RegistrarEvento,
) -> None:
    evento = await registrar.ejecutar(_compra())

    assert evento.id_usuario == ID_JUGADOR
    assert evento.ip_origen == "10.0.0.5"
    assert evento.fecha_evento == datetime(2026, 11, 20, 15, 0, tzinfo=UTC)
    assert evento.datos_nuevos == '{"saldo_regular":15000,"valor_simulado":"250.00"}'


async def test_tipo_de_evento_desconocido_se_rechaza(registrar: RegistrarEvento) -> None:
    with pytest.raises(ErrorValidacion) as error:
        await registrar.ejecutar(NuevoEvento("borrar_todo", "x", "10.0.0.1"))

    assert error.value.codigo == "TIPO_EVENTO_DESCONOCIDO"


async def test_la_descripcion_se_recorta_a_500_caracteres(registrar: RegistrarEvento) -> None:
    evento = await registrar.ejecutar(NuevoEvento("acceso_fallido", "x" * 600, "10.0.0.1"))

    assert len(evento.descripcion_evento) == 500


def test_json_canonico_no_depende_del_orden_de_las_claves() -> None:
    assert serializar_datos({"b": 1, "a": 2}) == serializar_datos({"a": 2, "b": 1})
    assert serializar_datos(None) is None


def test_el_catalogo_no_tiene_nombres_repetidos() -> None:
    assert len(NOMBRES_EVENTO) == len(TIPOS_EVENTO)


async def test_rnf05_cadena_integra(
    registrar: RegistrarEvento, repositorio: RepositorioEnMemoria
) -> None:
    for monto in (500, 1000, 2500):
        await registrar.ejecutar(_compra(monto))

    resultado = await VerificarCadena(repositorio).ejecutar()

    assert resultado.integra
    assert resultado.total_eventos == 3


@pytest.mark.parametrize(
    "cambio",
    [{"descripcion_evento": "Compra de 1 ficha"}, {"datos_nuevos": '{"saldo_regular":999999}'}],
)
async def test_rnf05_detecta_un_evento_alterado(
    registrar: RegistrarEvento, repositorio: RepositorioEnMemoria, cambio: dict[str, str]
) -> None:
    for monto in (500, 1000, 2500):
        await registrar.ejecutar(_compra(monto))
    repositorio.alterar(1, **cambio)

    resultado = await VerificarCadena(repositorio).ejecutar()

    assert not resultado.integra
    assert resultado.id_primer_evento_alterado == repositorio.eventos[1].id_evento


async def test_rnf05_detecta_un_evento_eliminado(
    registrar: RegistrarEvento, repositorio: RepositorioEnMemoria
) -> None:
    for monto in (500, 1000, 2500):
        await registrar.ejecutar(_compra(monto))
    del repositorio.eventos[1]

    assert not verificar_cadena(repositorio.eventos).integra


async def test_rn21_la_consulta_del_auditor_queda_auditada(
    registrar: RegistrarEvento, repositorio: RepositorioEnMemoria
) -> None:
    await registrar.ejecutar(_compra())
    caso = ConsultarBitacora(repositorio, registrar)

    pagina = await caso.ejecutar(
        AUDITOR, FiltroEventos(id_usuario=ID_JUGADOR), pagina=1, tamano=500, ip_origen="10.0.0.9"
    )

    assert pagina.total == 1
    consulta = repositorio.eventos[-1]
    assert consulta.tipo_evento == "consulta_auditoria"
    assert str(consulta.id_usuario) == AUDITOR.id_usuario
    assert str(ID_JUGADOR) in (consulta.datos_nuevos or "")


async def test_consulta_filtra_por_tipo_y_fecha(
    registrar: RegistrarEvento, repositorio: RepositorioEnMemoria
) -> None:
    await registrar.ejecutar(_compra())
    await registrar.ejecutar(NuevoEvento("acceso_exitoso", "Acceso", "10.0.0.1", ID_JUGADOR))
    caso = ConsultarBitacora(repositorio, registrar)
    momento = datetime(2026, 11, 20, 15, 0, tzinfo=UTC)

    pagina = await caso.ejecutar(
        AUDITOR,
        FiltroEventos(tipo_evento="acceso_exitoso", desde=momento, hasta=momento),
        pagina=0,
        tamano=0,
        ip_origen="10.0.0.9",
    )

    assert [e.tipo_evento for e in pagina.eventos] == ["acceso_exitoso"]
