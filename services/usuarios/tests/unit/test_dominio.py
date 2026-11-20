"""Reglas de dominio de ms-usuarios (RN-01, RN-02, RN-04, RN-07 a RN-09, RNF-02, Apéndice C)."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from app.domain.activacion import EstadoCodigo, generar_codigo
from app.domain.billetera import (
    Billetera,
    TipoFicha,
    inicio_del_dia_ecuador,
    proxima_medianoche_ecuador,
    validar_paquete,
    valor_simulado,
    verificar_limite_compras,
)
from app.domain.cuenta import (
    TRANSICIONES,
    EstadoCuenta,
    EventoCuenta,
    bloqueo_vencido,
    transicionar,
    validar_contrasena,
)
from app.domain.errores import ErrorConflicto, ErrorReglaNegocio, ErrorValidacion
from app.domain.identidad import (
    digito_verificador,
    edad_en,
    enmascarar_cedula,
    validar_cedula,
    verificar_mayoria_de_edad,
)

HOY = date(2026, 11, 20)


# ------------------------------------------------------------------ RN-02 cédula
@pytest.mark.parametrize("cedula", ["1712345675", "0912345675", "1103551113", "1700000001"])
def test_rn02_cedulas_validas(cedula: str) -> None:
    validar_cedula(cedula)


@pytest.mark.parametrize(
    ("cedula", "codigo"),
    [
        ("171234567", "CEDULA_FORMATO_INVALIDO"),
        ("17123456755", "CEDULA_FORMATO_INVALIDO"),
        ("17123A5675", "CEDULA_FORMATO_INVALIDO"),
        ("2512345675", "CEDULA_INVALIDA"),
        ("1762345675", "CEDULA_INVALIDA"),
        ("1712345670", "CEDULA_DIGITO_VERIFICADOR"),
    ],
)
def test_rn02_cedulas_invalidas(cedula: str, codigo: str) -> None:
    with pytest.raises(ErrorValidacion) as error:
        validar_cedula(cedula)

    assert error.value.codigo == codigo
    assert error.value.regla == "RN-02"


def test_digito_verificador_modulo_10() -> None:
    assert digito_verificador("171234567") == 5
    assert digito_verificador("170000000") == 1


def test_rnf04_la_cedula_se_muestra_enmascarada() -> None:
    assert enmascarar_cedula("5675") == "******5675"


# ------------------------------------------------------------------ RN-01 edad
@pytest.mark.parametrize(
    ("nacimiento", "edad"),
    [(date(2006, 5, 14), 20), (date(2008, 11, 20), 18), (date(2008, 11, 21), 17)],
)
def test_edad_cumplida_a_la_fecha(nacimiento: date, edad: int) -> None:
    assert edad_en(nacimiento, HOY) == edad


def test_rn01_aspirante_de_17_anios_se_rechaza() -> None:
    with pytest.raises(ErrorReglaNegocio) as error:
        verificar_mayoria_de_edad(date(2009, 8, 15), HOY)

    assert error.value.codigo == "MENOR_DE_EDAD"
    assert error.value.regla == "RN-01"


def test_rn01_cumple_18_hoy_puede_registrarse() -> None:
    verificar_mayoria_de_edad(date(2008, 11, 20), HOY)


def test_fecha_de_nacimiento_futura_es_invalida() -> None:
    with pytest.raises(ErrorValidacion):
        verificar_mayoria_de_edad(date(2027, 1, 1), HOY)


# ------------------------------------------------------------------ RNF-02 contraseña
@pytest.mark.parametrize(
    "contrasena", ["corta1", "solamenteletras", "1234567890", "ñandú12345a"[:9]]
)
def test_rnf02_contrasenas_debiles(contrasena: str) -> None:
    with pytest.raises(ErrorValidacion) as error:
        validar_contrasena(contrasena)

    assert error.value.codigo == "CONTRASENA_DEBIL"


def test_rnf02_contrasena_valida() -> None:
    validar_contrasena("Ruleta2026segura")


# ------------------------------------------------------------------ Apéndice C
@pytest.mark.parametrize(("origen_evento", "destino"), list(TRANSICIONES.items()))
def test_transiciones_del_diagrama(
    origen_evento: tuple[EstadoCuenta, EventoCuenta], destino: EstadoCuenta
) -> None:
    assert transicionar(*origen_evento) == destino


@pytest.mark.parametrize(
    ("estado", "evento"),
    [
        (EstadoCuenta.RECHAZADA, EventoCuenta.CODIGO_VALIDO),
        (EstadoCuenta.PENDIENTE_VERIFICACION, EventoCuenta.CODIGO_VALIDO),
        (EstadoCuenta.SUSPENDIDA, EventoCuenta.FIN_BLOQUEO),
        (EstadoCuenta.PAUSADA, EventoCuenta.SUSPENDER),
    ],
)
def test_transiciones_fuera_del_diagrama_se_rechazan(
    estado: EstadoCuenta, evento: EventoCuenta
) -> None:
    with pytest.raises(ErrorConflicto):
        transicionar(estado, evento)


def test_bloqueo_vence_a_los_15_minutos() -> None:
    ahora = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
    assert not bloqueo_vencido(ahora + timedelta(minutes=1), ahora)
    assert bloqueo_vencido(ahora, ahora)
    assert not bloqueo_vencido(None, ahora)


# ------------------------------------------------------------------ RN-04 código
def test_rn04_codigo_de_seis_digitos() -> None:
    codigos = {generar_codigo() for _ in range(50)}
    assert all(len(c) == 6 and c.isdigit() for c in codigos)
    assert len(codigos) > 1


@pytest.mark.parametrize(
    ("codigo", "estado"),
    [
        ("CODIGO_VENCIDO", EstadoCodigo(datetime(2026, 11, 20, 11, 59, tzinfo=UTC), 0, False)),
        ("CODIGO_AGOTADO", EstadoCodigo(datetime(2026, 11, 20, 12, 10, tzinfo=UTC), 5, False)),
        ("CODIGO_UTILIZADO", EstadoCodigo(datetime(2026, 11, 20, 12, 10, tzinfo=UTC), 0, True)),
    ],
)
def test_rn04_codigo_no_disponible(codigo: str, estado: EstadoCodigo) -> None:
    with pytest.raises(ErrorReglaNegocio) as error:
        estado.verificar_disponible(datetime(2026, 11, 20, 12, 0, tzinfo=UTC))

    assert error.value.codigo == codigo


def test_rn04_quinto_intento_fallido_agota_el_codigo() -> None:
    estado = EstadoCodigo(datetime(2026, 11, 20, 12, 10, tzinfo=UTC), 3, False)
    assert estado.registrar_intento_fallido() == 1
    assert estado.registrar_intento_fallido() == 0
    with pytest.raises(ErrorReglaNegocio):
        estado.verificar_disponible(datetime(2026, 11, 20, 12, 0, tzinfo=UTC))


# ------------------------------------------------------------------ RN-07 a RN-09
def test_rn07_cada_ficha_vale_diez_centavos() -> None:
    assert valor_simulado(2500) == Decimal("250.00")
    assert valor_simulado(500) == Decimal("50.00")


@pytest.mark.parametrize("cantidad", [500, 1000, 2500, 5000])
def test_rn08_paquetes_permitidos(cantidad: int) -> None:
    validar_paquete(cantidad)


@pytest.mark.parametrize("cantidad", [0, 100, 2000, 10000])
def test_rn08_otros_montos_se_rechazan(cantidad: int) -> None:
    with pytest.raises(ErrorValidacion):
        validar_paquete(cantidad)


def test_cp05_acreditar_regulares_devuelve_saldo_resultante() -> None:
    billetera = Billetera(saldo_regular=12500, saldo_promocional=150)

    assert billetera.acreditar(TipoFicha.REGULAR, 2500) == 15000
    assert billetera.saldo_promocional == 150


def test_acreditar_un_monto_no_positivo_se_rechaza() -> None:
    with pytest.raises(ErrorValidacion):
        Billetera(0, 0).acreditar(TipoFicha.PROMOCIONAL, 0)


def test_rn09_la_cuarta_compra_del_dia_se_bloquea() -> None:
    ahora = datetime(2026, 11, 20, 17, 0, tzinfo=UTC)
    verificar_limite_compras(2, 3, ahora)
    with pytest.raises(ErrorReglaNegocio) as error:
        verificar_limite_compras(3, 3, ahora)

    assert error.value.codigo == "LIMITE_COMPRAS_ALCANZADO"
    assert "00:00" in error.value.mensaje


def test_el_dia_se_reinicia_a_las_00_00_de_ecuador() -> None:
    # 2026-11-21 03:30 UTC = 2026-11-20 22:30 en Guayaquil (UTC-5).
    ahora = datetime(2026, 11, 21, 3, 30, tzinfo=UTC)

    assert inicio_del_dia_ecuador(ahora) == datetime(2026, 11, 20, 5, 0, tzinfo=UTC)
    assert proxima_medianoche_ecuador(ahora) == datetime(2026, 11, 21, 5, 0, tzinfo=UTC)
