"""Casos de uso de ms-usuarios (CP-01 a CP-05, CP-R02, PA-01 a PA-03)."""

import uuid
from dataclasses import replace
from datetime import date, timedelta

import pytest

from app.application.acceso import (
    ConsultarPerfil,
    IniciarSesion,
    RenovarSesion,
    SolicitudAcceso,
)
from app.application.billetera import (
    ComprarPaquete,
    ConsultarMovimientos,
    ConsultarSaldo,
    ListarPaquetes,
)
from app.application.cuentas import (
    ActivarCuenta,
    Dependencias,
    ReenviarCodigo,
    RegistrarJugador,
    ReintentarVerificaciones,
    SolicitudRegistro,
)
from app.application.movimientos_juego import MovimientoJuego, RegistrarMovimientoJuego
from app.application.puertos import Usuario
from app.domain.billetera import TipoTransaccion
from app.domain.cuenta import EstadoCuenta
from app.domain.errores import (
    ErrorConflicto,
    ErrorNoAutenticado,
    ErrorNoEncontrado,
    ErrorPermiso,
    ErrorReglaNegocio,
    ErrorServicioExterno,
    ErrorValidacion,
)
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

IP = "190.95.10.20"
ANA = SolicitudRegistro(
    nombres="Ana",
    apellidos="Torres",
    cedula="1712345675",
    fecha_nacimiento=date(2006, 5, 14),
    correo="ana@correo.ec",
    nombre_usuario="anatorres",
    contrasena="Ruleta2026segura",
    consentimiento_datos=True,
    ip_origen=IP,
)


class Entorno:
    def __init__(self) -> None:
        self.base = BaseEnMemoria()
        self.auditoria = AuditoriaEnMemoria()
        self.identidad = IdentidadSimulada()
        self.correo = CorreoEnMemoria()
        self.reloj = Reloj()
        self.cifrador = CifradorReversible()
        self.d = Dependencias(
            self.base.unidad, self.auditoria, self.cifrador, self.correo, self.reloj
        )

    def registrar(self) -> RegistrarJugador:
        return RegistrarJugador(self.d, self.identidad, HasherSimple())

    def acceder(self) -> IniciarSesion:
        return IniciarSesion(
            self.base.unidad,
            self.auditoria,
            HasherSimple(),
            EmisorSimple(),
            TotpSimple(),
            self.cifrador,
            self.reloj,
        )

    def comprar(self) -> ComprarPaquete:
        return ComprarPaquete(self.base.unidad, self.auditoria, self.reloj)

    async def jugador_activo(self, solicitud: SolicitudRegistro = ANA) -> Usuario:
        resultado = await self.registrar().ejecutar(solicitud)
        codigo = self.correo.ultimo_codigo(solicitud.correo)
        await ActivarCuenta(self.d).ejecutar(solicitud.correo, codigo, IP)
        return self.base.datos.usuarios[resultado.id_usuario]

    def fijar_saldo(self, usuario: Usuario, regular: int) -> None:
        self.base.datos.billeteras[usuario.id_usuario].saldo_regular = regular

    def usuario(self, correo: str = ANA.correo) -> Usuario:
        return next(u for u in self.base.datos.usuarios.values() if u.correo == correo)


@pytest.fixture
def e() -> Entorno:
    return Entorno()


async def test_la_apuesta_alerta_y_bloquea_segun_el_consumo_regular(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    e.fijar_saldo(usuario, 2500)
    registrar = RegistrarMovimientoJuego(e.base.unidad, e.auditoria, e.reloj)
    apuesta = MovimientoJuego(usuario.id_usuario, uuid.uuid4(), TipoTransaccion.APUESTA, 1750, IP)
    e.base.datos.pausados.add(usuario.id_usuario)
    with pytest.raises(ErrorReglaNegocio, match="en pausa"):
        await registrar.ejecutar(apuesta)
    e.base.datos.pausados.clear()

    primero = await registrar.ejecutar(apuesta)
    segundo = await registrar.ejecutar(replace(apuesta, id_partida=uuid.uuid4(), monto=400))
    repetido = await registrar.ejecutar(apuesta)

    assert (primero.apostado_hoy, segundo.apostado_hoy, repetido.apostado_hoy) == (1600, 2000, 2000)
    assert segundo.saldo_regular == 500
    criticos = {"alerta_limite", "bloqueo_limite"}
    assert [ev.tipo_evento for ev in e.auditoria.eventos if ev.tipo_evento in criticos] == [
        "alerta_limite",
        "bloqueo_limite",
    ]
    with pytest.raises(ErrorReglaNegocio, match="límite diario"):
        await registrar.ejecutar(replace(apuesta, id_partida=uuid.uuid4(), monto=50))


# ------------------------------------------------------------------ CP-01 / CP-02 registro
async def test_pa01_cp01_registro_valido_queda_pendiente_de_activacion(e: Entorno) -> None:
    resultado = await e.registrar().ejecutar(ANA)

    assert resultado.estado_cuenta is EstadoCuenta.PENDIENTE_ACTIVACION
    persona = next(iter(e.base.datos.personas.values()))
    assert persona.estado_verificacion == "verificada"
    assert "1712345675" not in persona.cedula_cifrada  # RNF-04: cifrada en reposo
    assert persona.cedula_ultimos4 == "5675"
    assert e.usuario().contrasena_hash != ANA.contrasena  # RNF-02: sin texto plano
    assert len(e.correo.enviados) == 1
    assert e.auditoria.tipos() == ["codigo_activacion_enviado", "registro_aceptado"]


async def test_cp01_sin_consentimiento_no_se_registra(e: Entorno) -> None:
    with pytest.raises(ErrorValidacion) as error:
        await e.registrar().ejecutar(replace(ANA, consentimiento_datos=False))

    assert error.value.codigo == "CONSENTIMIENTO_REQUERIDO"
    assert e.base.datos.usuarios == {}


@pytest.mark.parametrize(
    ("cambio", "codigo", "regla"),
    [
        ({"cedula": "1712345670"}, "CEDULA_DIGITO_VERIFICADOR", "RN-02"),
        ({"cedula": "17123"}, "CEDULA_FORMATO_INVALIDO", "RN-02"),
        ({"cedula": "1723456784", "fecha_nacimiento": date(2009, 8, 15)}, "MENOR_DE_EDAD", "RN-01"),
        ({"fecha_nacimiento": date(1999, 1, 1)}, "IDENTIDAD_NO_CONFIRMADA", "RN-02"),
        ({"contrasena": "corta1"}, "CONTRASENA_DEBIL", "RNF-02"),
    ],
)
async def test_pa02_cp02_rechazos_quedan_en_auditoria(
    e: Entorno, cambio: dict[str, object], codigo: str, regla: str
) -> None:
    with pytest.raises((ErrorValidacion, ErrorReglaNegocio)) as error:
        await e.registrar().ejecutar(replace(ANA, **cambio))  # type: ignore[arg-type]

    assert error.value.codigo == codigo
    assert error.value.regla == regla
    assert e.base.datos.usuarios == {}
    rechazo = e.auditoria.eventos[-1]
    assert rechazo.tipo_evento == "registro_rechazado"
    assert rechazo.datos_nuevos is not None and rechazo.datos_nuevos["motivo"] == codigo


@pytest.mark.parametrize(
    ("cambio", "codigo"),
    [
        ({"correo": "otra@correo.ec", "nombre_usuario": "otra"}, "CEDULA_REGISTRADA"),
        ({"cedula": "1756789010", "fecha_nacimiento": date(1985, 3, 20)}, "CORREO_REGISTRADO"),
        (
            {"cedula": "1756789010", "fecha_nacimiento": date(1985, 3, 20), "correo": "b@c.ec"},
            "NOMBRE_USUARIO_EN_USO",
        ),
    ],
)
async def test_pa02_rn03_duplicados_se_rechazan(
    e: Entorno, cambio: dict[str, object], codigo: str
) -> None:
    await e.registrar().ejecutar(ANA)

    with pytest.raises(ErrorConflicto) as error:
        await e.registrar().ejecutar(replace(ANA, **cambio))  # type: ignore[arg-type]

    assert error.value.codigo == codigo
    assert e.auditoria.tipos()[-1] == "registro_rechazado"


async def test_cp02_identidad_sin_respuesta_deja_la_cuenta_pendiente(e: Entorno) -> None:
    e.identidad.caido = True

    resultado = await e.registrar().ejecutar(ANA)

    assert resultado.estado_cuenta is EstadoCuenta.PENDIENTE_VERIFICACION
    assert e.correo.enviados == []  # no se activa sin verificación

    e.identidad.caido = False
    assert await ReintentarVerificaciones(e.d, e.identidad).ejecutar() == 1
    assert e.usuario().estado_cuenta is EstadoCuenta.PENDIENTE_ACTIVACION
    assert len(e.correo.enviados) == 1
    assert "verificacion_identidad" in e.auditoria.tipos()


async def test_reintento_que_no_coincide_rechaza_la_cuenta(e: Entorno) -> None:
    e.identidad.caido = True
    await e.registrar().ejecutar(replace(ANA, fecha_nacimiento=date(1999, 1, 1)))
    e.identidad.caido = False

    await ReintentarVerificaciones(e.d, e.identidad).ejecutar()

    assert e.usuario().estado_cuenta is EstadoCuenta.RECHAZADA


async def test_reintento_sin_respuesta_no_cambia_nada(e: Entorno) -> None:
    e.identidad.caido = True
    await e.registrar().ejecutar(ANA)

    assert await ReintentarVerificaciones(e.d, e.identidad).ejecutar() == 0
    assert e.usuario().estado_cuenta is EstadoCuenta.PENDIENTE_VERIFICACION


async def test_rf14_si_la_auditoria_falla_el_registro_se_revierte(e: Entorno) -> None:
    e.auditoria.fallar = True

    with pytest.raises(ErrorServicioExterno):
        await e.registrar().ejecutar(ANA)

    assert e.base.datos.usuarios == {}


# ------------------------------------------------------------------ CP-03 activación
async def test_pa01_cp03_activacion_acredita_150_promocionales(e: Entorno) -> None:
    usuario = await e.jugador_activo()

    assert usuario.estado_cuenta is EstadoCuenta.ACTIVA
    billetera = e.base.datos.billeteras[usuario.id_usuario]
    assert (billetera.saldo_regular, billetera.saldo_promocional) == (0, 150)
    assert {"activacion_cuenta", "bono_promocional"} <= set(e.auditoria.tipos())


async def test_rn05_el_bono_se_acredita_una_sola_vez_por_cedula(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    # Otra cuenta con la misma cédula (p. ej. restaurada): no recibe un segundo bono.
    persona = e.base.datos.personas[usuario.id_persona]
    otra_persona = replace(persona, id_persona=uuid.uuid4())
    otro = replace(
        usuario,
        id_usuario=uuid.uuid4(),
        id_persona=otra_persona.id_persona,
        correo="ana2@correo.ec",
        estado_cuenta=EstadoCuenta.PENDIENTE_ACTIVACION,
    )
    e.base.datos.personas[otra_persona.id_persona] = otra_persona
    e.base.datos.usuarios[otro.id_usuario] = otro
    await ReenviarCodigo(e.d).ejecutar("ana2@correo.ec", IP)

    resultado = await ActivarCuenta(e.d).ejecutar(
        "ana2@correo.ec", e.correo.ultimo_codigo("ana2@correo.ec"), IP
    )

    assert not resultado.bono_acreditado
    assert resultado.saldo_promocional == 0


async def test_cp03_codigo_vencido_se_rechaza_y_se_puede_pedir_otro(e: Entorno) -> None:
    await e.registrar().ejecutar(ANA)
    viejo = e.correo.ultimo_codigo(ANA.correo)
    e.reloj.avanzar(minutes=16)

    with pytest.raises(ErrorReglaNegocio) as error:
        await ActivarCuenta(e.d).ejecutar(ANA.correo, viejo, IP)
    assert error.value.codigo == "CODIGO_VENCIDO"

    await ReenviarCodigo(e.d).ejecutar(ANA.correo, IP)
    nuevo = e.correo.ultimo_codigo(ANA.correo)
    resultado = await ActivarCuenta(e.d).ejecutar(ANA.correo, nuevo, IP)
    assert resultado.saldo_promocional == 150


async def test_rn04_quinto_intento_incorrecto_agota_el_codigo(e: Entorno) -> None:
    await e.registrar().ejecutar(ANA)
    correcto = e.correo.ultimo_codigo(ANA.correo)
    incorrecto = "000000" if correcto != "000000" else "111111"

    for restantes in (4, 3, 2, 1, 0):
        with pytest.raises(ErrorReglaNegocio, match=f"quedan {restantes} intentos"):
            await ActivarCuenta(e.d).ejecutar(ANA.correo, incorrecto, IP)

    with pytest.raises(ErrorReglaNegocio) as error:
        await ActivarCuenta(e.d).ejecutar(ANA.correo, correcto, IP)
    assert error.value.codigo == "CODIGO_AGOTADO"
    assert e.auditoria.tipos().count("activacion_fallida") == 5


async def test_activacion_sin_cuenta_pendiente(e: Entorno) -> None:
    with pytest.raises(ErrorReglaNegocio) as error:
        await ActivarCuenta(e.d).ejecutar("nadie@correo.ec", "123456", IP)

    assert error.value.codigo == "ACTIVACION_NO_PENDIENTE"


async def test_reenvio_a_un_correo_desconocido_no_revela_nada(e: Entorno) -> None:
    await ReenviarCodigo(e.d).ejecutar("nadie@correo.ec", IP)

    assert e.correo.enviados == []


# ------------------------------------------------------------------ CP-04 / CP-R02 acceso
async def test_cp04_jugador_activo_inicia_sesion(e: Entorno) -> None:
    await e.jugador_activo()

    resultado = await e.acceder().ejecutar(SolicitudAcceso(ANA.correo, ANA.contrasena, IP))

    assert resultado.token is not None
    assert resultado.usuario is not None and resultado.usuario.rol == "jugador"
    assert e.usuario().ultimo_acceso == e.reloj.ahora
    assert e.auditoria.tipos()[-1] == "acceso_exitoso"


async def test_cp04_cpr02_tercer_intento_fallido_bloquea_15_minutos(e: Entorno) -> None:
    await e.jugador_activo()
    acceso = e.acceder()
    malo = SolicitudAcceso(ANA.correo, "Equivocada2026", IP)

    for _ in range(2):
        with pytest.raises(ErrorNoAutenticado):
            await acceso.ejecutar(malo)
    with pytest.raises(ErrorPermiso) as error:
        await acceso.ejecutar(malo)

    assert error.value.codigo == "CUENTA_BLOQUEADA"
    assert e.usuario().estado_cuenta is EstadoCuenta.BLOQUEADA
    assert e.usuario().bloqueo_hasta == e.reloj.ahora + timedelta(minutes=15)
    assert "bloqueo_por_intentos" in e.auditoria.tipos()

    # Aun con la contraseña correcta, sigue bloqueada durante los 15 minutos.
    with pytest.raises(ErrorPermiso):
        await acceso.ejecutar(SolicitudAcceso(ANA.correo, ANA.contrasena, IP))

    e.reloj.avanzar(minutes=15)
    resultado = await acceso.ejecutar(SolicitudAcceso(ANA.correo, ANA.contrasena, IP))
    assert resultado.token is not None
    assert e.usuario().intentos_fallidos == 0


async def test_correo_inexistente_es_credencial_invalida_y_se_audita(e: Entorno) -> None:
    with pytest.raises(ErrorNoAutenticado) as error:
        await e.acceder().ejecutar(SolicitudAcceso("x@y.ec", "Clave123456", IP))

    assert error.value.codigo == "CREDENCIALES_INVALIDAS"
    assert e.auditoria.tipos() == ["acceso_fallido"]


@pytest.mark.parametrize(
    ("estado", "codigo"),
    [
        (EstadoCuenta.PENDIENTE_ACTIVACION, "CUENTA_PENDIENTE_ACTIVACION"),
        (EstadoCuenta.PENDIENTE_VERIFICACION, "CUENTA_PENDIENTE_VERIFICACION"),
        (EstadoCuenta.SUSPENDIDA, "CUENTA_SUSPENDIDA"),
    ],
)
async def test_cuenta_inactiva_no_inicia_sesion(
    e: Entorno, estado: EstadoCuenta, codigo: str
) -> None:
    await e.registrar().ejecutar(ANA)
    e.usuario().estado_cuenta = estado

    with pytest.raises(ErrorPermiso) as error:
        await e.acceder().ejecutar(SolicitudAcceso(ANA.correo, ANA.contrasena, IP))

    assert error.value.codigo == codigo


async def test_rnf02_administrador_enrola_y_usa_el_segundo_factor(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    usuario.rol = "administrador"
    usuario.segundo_factor = True
    acceso = e.acceder()
    solicitud = SolicitudAcceso(ANA.correo, ANA.contrasena, IP)

    enrolamiento = await acceso.ejecutar(solicitud)
    assert enrolamiento.segundo_factor_requerido
    assert enrolamiento.enrolamiento_uri and "SECRETO123" in enrolamiento.enrolamiento_uri
    assert enrolamiento.token is None

    sin_codigo = await acceso.ejecutar(solicitud)
    assert sin_codigo.segundo_factor_requerido and sin_codigo.enrolamiento_uri is None

    with pytest.raises(ErrorNoAutenticado):
        await acceso.ejecutar(replace(solicitud, codigo_totp="000000"))

    correcto = await acceso.ejecutar(replace(solicitud, codigo_totp="321OTERCES"))
    assert correcto.token is not None and correcto.usuario is not None
    assert correcto.usuario.rol == "administrador"


async def test_renovar_sesion_y_perfil(e: Entorno) -> None:
    usuario = await e.jugador_activo()

    renovado, token = await RenovarSesion(e.base.unidad, EmisorSimple(), e.reloj).ejecutar(
        usuario.id_usuario
    )
    perfil = await ConsultarPerfil(e.base.unidad).ejecutar(usuario.id_usuario)

    assert token.expira == e.reloj.ahora + timedelta(minutes=30)
    assert renovado.id_usuario == usuario.id_usuario
    assert perfil.cedula_enmascarada == "******5675"
    assert perfil.nombres == "Ana"


async def test_renovar_una_sesion_suspendida_se_rechaza(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    e.usuario().estado_cuenta = EstadoCuenta.SUSPENDIDA

    with pytest.raises(ErrorNoAutenticado):
        await RenovarSesion(e.base.unidad, EmisorSimple(), e.reloj).ejecutar(usuario.id_usuario)


async def test_perfil_de_usuario_inexistente(e: Entorno) -> None:
    with pytest.raises(ErrorNoEncontrado):
        await ConsultarPerfil(e.base.unidad).ejecutar(uuid.uuid4())


# ------------------------------------------------------------------ CP-05 billetera
async def test_pa03_cp05_compra_de_2500_con_12500_y_una_compra_usada(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    comprar = e.comprar()
    await comprar.ejecutar(usuario.id_usuario, e.base.paquete(500), IP)  # 1 de 3 usadas
    e.fijar_saldo(usuario, 12500)

    comprobante = await comprar.ejecutar(usuario.id_usuario, e.base.paquete(2500), IP)

    assert comprobante.billetera.saldo_regular == 15000
    assert str(comprobante.transaccion.valor_simulado) == "250.00"
    assert comprobante.transaccion.saldo_resultante == 15000
    assert (comprobante.compras_hoy, comprobante.limite_compras) == (2, 3)
    compra = e.auditoria.eventos[-1]
    assert compra.tipo_evento == "compra_fichas"
    assert compra.datos_nuevos is not None and compra.datos_nuevos["valor_simulado"] == "250.00"
    assert compra.ip_origen == IP


async def test_pa03_rn09_cuarta_compra_del_dia_bloqueada_hasta_las_00(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    comprar = e.comprar()
    for _ in range(3):
        await comprar.ejecutar(usuario.id_usuario, e.base.paquete(500), IP)

    with pytest.raises(ErrorReglaNegocio) as error:
        await comprar.ejecutar(usuario.id_usuario, e.base.paquete(500), IP)

    assert error.value.codigo == "LIMITE_COMPRAS_ALCANZADO"
    assert error.value.regla == "RN-09"
    assert e.base.datos.billeteras[usuario.id_usuario].saldo_regular == 1500
    assert e.auditoria.tipos()[-1] == "compra_rechazada"

    # 12:00 en Ecuador + 12 h = 00:00 del día siguiente: el límite se libera.
    e.reloj.avanzar(hours=12)
    comprobante = await comprar.ejecutar(usuario.id_usuario, e.base.paquete(500), IP)
    assert comprobante.compras_hoy == 1


async def test_kpi01_saldo_igual_a_la_suma_del_historial(e: Entorno) -> None:
    usuario = await e.jugador_activo()
    comprar = e.comprar()
    for cantidad in (500, 2500, 1000):
        await comprar.ejecutar(usuario.id_usuario, e.base.paquete(cantidad), IP)

    pagina = await ConsultarMovimientos(e.base.unidad).ejecutar(usuario.id_usuario, 1, 500)
    saldo = await ConsultarSaldo(e.base.unidad, e.reloj).ejecutar(usuario.id_usuario)

    regulares = sum(t.monto_fichas for t in pagina.movimientos if t.tipo_ficha == "regular")
    promocionales = sum(t.monto_fichas for t in pagina.movimientos if t.tipo_ficha == "promocional")
    assert saldo.billetera.saldo_regular == regulares == 4000
    assert saldo.billetera.saldo_promocional == promocionales == 150
    assert (saldo.compras_hoy, saldo.limite_compras) == (3, 3)
    assert pagina.total == 4


@pytest.mark.parametrize(
    ("preparar", "codigo", "regla"),
    [
        ("pausa", "CUENTA_EN_PAUSA", "RN-13"),
        ("suspendida", "CUENTA_NO_ACTIVA", "RN-04"),
    ],
)
async def test_compra_rechazada_si_la_cuenta_no_esta_activa(
    e: Entorno, preparar: str, codigo: str, regla: str
) -> None:
    usuario = await e.jugador_activo()
    if preparar == "pausa":
        e.base.datos.pausados.add(usuario.id_usuario)
    else:
        e.usuario().estado_cuenta = EstadoCuenta.SUSPENDIDA

    with pytest.raises(ErrorReglaNegocio) as error:
        await e.comprar().ejecutar(usuario.id_usuario, e.base.paquete(500), IP)

    assert (error.value.codigo, error.value.regla) == (codigo, regla)


async def test_paquete_inexistente(e: Entorno) -> None:
    usuario = await e.jugador_activo()

    with pytest.raises(ErrorNoEncontrado):
        await e.comprar().ejecutar(usuario.id_usuario, uuid.uuid4(), IP)


async def test_sin_billetera_no_hay_saldo(e: Entorno) -> None:
    resultado = await e.registrar().ejecutar(ANA)

    with pytest.raises(ErrorNoEncontrado):
        await ConsultarSaldo(e.base.unidad, e.reloj).ejecutar(resultado.id_usuario)


async def test_paquetes_ordenados_por_cantidad(e: Entorno) -> None:
    paquetes = await ListarPaquetes(e.base.unidad).ejecutar()

    assert [p.cantidad_fichas for p in paquetes] == [500, 1000, 2500, 5000]
