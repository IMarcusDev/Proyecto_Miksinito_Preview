"""Adaptadores HTTP de IUsuarios, IAuditoria e IJuego."""

from typing import Any, Literal
from uuid import UUID

import httpx
from pydantic import BaseModel, Field, StrictInt, ValidationError

from app.domain.errores import ErrorReglaNegocio, ErrorServicioExterno
from app.infrastructure.configuracion import obtener_configuracion
from app.infrastructure.http import obtener_cliente_http


class SaldoJuego(BaseModel):
    saldo_regular: int = Field(ge=0)
    saldo_promocional: int = Field(ge=0)
    apostado_hoy: int = Field(ge=0)
    limite_apuestas: int = Field(gt=0)


class ResultadoJuego(BaseModel):
    resultado: list[str] = Field(min_length=1, max_length=10)
    premio: StrictInt = Field(ge=0, le=250_000)


class RechazoDebito(BaseModel):
    codigo: str
    mensaje: str
    regla: str | None = None


class PremioNoAplicado(ErrorServicioExterno):
    """La billetera confirmó que revirtió el crédito del premio."""


async def _post(url: str, cuerpo: dict[str, Any]) -> httpx.Response:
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
    ruta: str, monto: int, minimo: int, maximo: int, version: int, pagos: dict[str, int]
) -> ResultadoJuego:
    respuesta = await _post(
        f"{ruta.rstrip('/')}/interno/juego/resolver",
        {
            "monto": monto,
            "minimo": minimo,
            "maximo": maximo,
            "version": version,
            "pagos": pagos,
        },
    )
    return _leer(respuesta, ResultadoJuego)


async def auditar(
    evento: str, usuario: UUID, partida: UUID, ip: str, datos: dict[str, Any]
) -> None:
    config = obtener_configuracion()
    respuesta = await _post(
        f"{config.url_ms_auditoria.rstrip('/')}/auditoria/eventos",
        {
            "tipo_evento": evento,
            "descripcion_evento": evento.replace("_", " ").capitalize(),
            "id_usuario": str(usuario),
            "ip_origen": ip,
            "datos_nuevos": {"id_partida": str(partida), **datos},
        },
    )
    if not respuesta.is_success:
        raise ErrorServicioExterno("La auditoría de la partida no está disponible.", regla="RN-20")
