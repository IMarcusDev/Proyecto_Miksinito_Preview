"""Adaptadores HTTP de IUsuarios, IAuditoria e IJuego."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

import httpx
from pydantic import BaseModel, ConfigDict, Field, StrictInt, ValidationError

from app.domain.errores import ErrorReglaNegocio, ErrorServicioExterno
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import obtener_cliente_http


class SaldoJuego(BaseModel):
    saldo_regular: int = Field(ge=0)
    saldo_promocional: int = Field(ge=0)
    apostado_hoy: int = Field(ge=0)
    limite_apuestas: int = Field(gt=0)


class LimitesSesion(BaseModel):
    minutos: int = Field(ge=30, le=240)
    en_pausa: bool


class ComprobanteCanje(BaseModel):
    id_transaccion: UUID
    cantidad_fichas: int
    valor_simulado: str
    saldo_regular: int
    fecha_transaccion: datetime


async def canjear(usuario: UUID, id_canje: UUID, cantidad: int, ip: str) -> ComprobanteCanje:
    url = obtener_configuracion().url_ms_usuarios.rstrip("/")
    respuesta = await _post(
        f"{url}/interno/billetera/canjes",
        {
            "id_usuario": str(usuario),
            "id_canje": str(id_canje),
            "cantidad_fichas": cantidad,
            "ip_origen": ip,
        },
    )
    if respuesta.status_code in (404, 409, 422):
        try:
            rechazo = RechazoDebito.model_validate_json(respuesta.content)
        except ValidationError as error:
            raise ErrorServicioExterno("Respuesta inválida de la billetera.") from error
        raise ErrorReglaNegocio(rechazo.mensaje, codigo=rechazo.codigo, regla=rechazo.regla)
    return _leer(respuesta, ComprobanteCanje)


async def limites_sesion(usuario: UUID) -> LimitesSesion:
    url = obtener_configuracion().url_ms_usuarios.rstrip("/")
    try:
        respuesta = await obtener_cliente_http().get(f"{url}/interno/juego-responsable/{usuario}")
    except httpx.HTTPError as error:
        raise ErrorServicioExterno("No se pudieron consultar los límites de juego.") from error
    return _leer(respuesta, LimitesSesion)


class ResultadoJuego(BaseModel):
    resultado: list[str] = Field(min_length=1, max_length=10)
    premio: StrictInt = Field(ge=0, le=250_000)
    pagos_apuestas: list[StrictInt] | None = None


class LineaApuesta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: str = Field(min_length=1, max_length=30)
    seleccion: str = Field(min_length=1, max_length=50)
    monto: StrictInt = Field(gt=0)


class VistaBlackjack(BaseModel):
    jugador: list[str]
    banca: list[str]
    puntos_jugador: int
    puntos_banca: int | None
    desenlace: Literal["en_curso", "ganadora", "natural", "empate", "perdida"]


class ResultadoBlackjack(BaseModel):
    estado: dict[str, Any]
    vista: VistaBlackjack
    premio: StrictInt = Field(ge=0, le=250_000)


class RechazoDebito(BaseModel):
    codigo: str
    mensaje: str
    regla: str | None = None


class PremioNoAplicado(ErrorServicioExterno):
    """La billetera confirmó que revirtió el crédito del premio."""


async def _post(url: str, cuerpo: dict[str, Any] | list[dict[str, Any]]) -> httpx.Response:
    try:
        return await obtener_cliente_http().post(url, json=cuerpo)
    except httpx.HTTPError as error:
        raise ErrorServicioExterno("No respondió un servicio de la partida.") from error


def _leer[T: BaseModel](respuesta: httpx.Response, modelo: type[T]) -> T:
    try:
        respuesta.raise_for_status()
        return modelo.model_validate_json(respuesta.content)
    except (httpx.HTTPError, ValidationError) as error:
        raise ErrorServicioExterno("Respuesta inválida de un servicio de la partida.") from error


async def movimiento(
    usuario: UUID,
    partida: UUID,
    tipo: Literal["apuesta", "premio", "devolucion"],
    monto: int,
    ip: str,
) -> SaldoJuego:
    config = obtener_configuracion()
    respuesta = await _post(
        f"{config.url_ms_usuarios.rstrip('/')}/interno/billetera/movimientos",
        {
            "id_usuario": str(usuario),
            "id_partida": str(partida),
            "tipo": tipo,
            "monto": monto,
            "ip_origen": ip,
        },
    )
    if tipo == "apuesta" and respuesta.status_code in (404, 409, 422):
        try:
            rechazo = RechazoDebito.model_validate_json(respuesta.content)
        except ValidationError as error:
            raise ErrorServicioExterno("Respuesta inválida de la billetera.") from error
        raise ErrorReglaNegocio(rechazo.mensaje, codigo=rechazo.codigo, regla=rechazo.regla)
    if tipo == "premio" and respuesta.status_code == 503:
        try:
            rechazo = RechazoDebito.model_validate_json(respuesta.content)
        except ValidationError:
            pass
        else:
            if rechazo.codigo == "AUDITORIA_NO_DISPONIBLE":
                raise PremioNoAplicado(rechazo.mensaje, regla=rechazo.regla)
    return _leer(respuesta, SaldoJuego)


async def resolver(
    ruta: str,
    monto: int,
    minimo: int,
    maximo: int,
    version: int,
    pagos: dict[str, int],
    *,
    apuestas: list[LineaApuesta] | None = None,
) -> ResultadoJuego:
    respuesta = await _post(
        f"{ruta.rstrip('/')}/interno/juego/resolver",
        {
            "monto": monto,
            "minimo": minimo,
            "maximo": maximo,
            "version": version,
            "pagos": pagos,
            **({"apuestas": [a.model_dump() for a in apuestas]} if apuestas else {}),
        },
    )
    return _leer(respuesta, ResultadoJuego)


async def validar_apuestas(
    ruta: str,
    monto: int,
    minimo: int,
    maximo: int,
    version: int,
    pagos: dict[str, int],
    apuestas: list[LineaApuesta],
) -> None:
    respuesta = await _post(
        f"{ruta.rstrip('/')}/interno/juego/validar",
        {
            "monto": monto,
            "minimo": minimo,
            "maximo": maximo,
            "version": version,
            "pagos": pagos,
            "apuestas": [a.model_dump() for a in apuestas],
        },
    )
    if respuesta.status_code == 422:
        rechazo = _leer_error(respuesta)
        raise ErrorReglaNegocio(rechazo.mensaje, codigo=rechazo.codigo, regla=rechazo.regla)
    if respuesta.status_code != 204:
        raise ErrorServicioExterno("No se pudieron validar las apuestas del juego.")


async def blackjack(
    ruta: str,
    monto: int,
    minimo: int,
    maximo: int,
    version: int,
    pagos: dict[str, str],
    *,
    accion: Literal["pedir", "plantarse"] | None = None,
    estado: dict[str, Any] | None = None,
) -> ResultadoBlackjack:
    operacion = "actuar" if accion else "iniciar"
    respuesta = await _post(
        f"{ruta.rstrip('/')}/interno/juego/{operacion}",
        {
            "monto": monto,
            "minimo": minimo,
            "maximo": maximo,
            "version": version,
            "pagos": pagos,
            **({"accion": accion, "estado": estado} if accion else {}),
        },
    )
    resultado = _leer(respuesta, ResultadoBlackjack)
    if resultado.vista.desenlace == "en_curso" and (
        len(resultado.vista.banca) != 1
        or resultado.vista.puntos_banca is not None
        or resultado.premio
    ):
        raise ErrorServicioExterno("La vista de blackjack contiene un resultado anticipado.")
    return resultado


def _leer_error(respuesta: httpx.Response) -> RechazoDebito:
    try:
        return RechazoDebito.model_validate_json(respuesta.content)
    except ValidationError as error:
        raise ErrorServicioExterno("Respuesta de validación inválida.") from error


async def auditar(
    evento: str, usuario: UUID, partida: UUID, ip: str, datos: dict[str, Any]
) -> None:
    await registrar_evento(evento, usuario, ip, {"id_partida": str(partida), **datos})


async def auditar_apuesta_y_resultado(
    usuario: UUID, partida: UUID, ip: str, monto: int, resultado: dict[str, Any]
) -> None:
    config = obtener_configuracion()
    respuesta = await _post(
        f"{config.url_ms_auditoria.rstrip('/')}/auditoria/eventos/lote",
        [
            _datos_evento("apuesta", usuario, ip, {"id_partida": str(partida), "monto": monto}),
            _datos_evento(
                "resultado_partida", usuario, ip, {"id_partida": str(partida), **resultado}
            ),
        ],
    )
    if not respuesta.is_success:
        raise ErrorServicioExterno("La auditoría no está disponible.", regla="RN-20")


async def registrar_evento(
    evento: str,
    usuario: UUID,
    ip: str,
    datos: dict[str, Any],
    anteriores: dict[str, Any] | None = None,
) -> None:
    config = obtener_configuracion()
    respuesta = await _post(
        f"{config.url_ms_auditoria.rstrip('/')}/auditoria/eventos",
        _datos_evento(evento, usuario, ip, datos, anteriores),
    )
    if not respuesta.is_success:
        raise ErrorServicioExterno("La auditoría no está disponible.", regla="RN-20")


def _datos_evento(
    evento: str,
    usuario: UUID,
    ip: str,
    datos: dict[str, Any],
    anteriores: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "tipo_evento": evento,
        "descripcion_evento": evento.replace("_", " ").capitalize(),
        "id_usuario": str(usuario),
        "ip_origen": ip,
        "datos_nuevos": datos,
        "datos_anteriores": anteriores,
    }
