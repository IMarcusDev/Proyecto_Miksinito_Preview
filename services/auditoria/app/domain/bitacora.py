"""Bitácora inalterable: cada evento encadena el hash SHA-256 del anterior (RN-20, RNF-05).

Alterar cualquier campo de un evento cambia su hash y rompe el enlace con el siguiente, por lo
que ``verificar_cadena`` detecta la primera alteración.
"""

import hashlib
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

HASH_GENESIS = "0" * 64


@dataclass(frozen=True)
class EventoAuditoria:
    """Evento registrado. ``tipo_evento`` es el nombre del catálogo (p. ej. ``compra_fichas``)."""

    id_evento: UUID
    tipo_evento: str
    id_usuario: UUID | None
    fecha_evento: datetime
    descripcion_evento: str
    datos_anteriores: str | None
    datos_nuevos: str | None
    ip_origen: str
    hash_anterior: str
    hash_evento: str


def serializar_datos(datos: Mapping[str, Any] | None) -> str | None:
    """JSON canónico (claves ordenadas) para que el hash no dependa del orden de los campos."""
    if datos is None:
        return None
    return json.dumps(datos, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def calcular_hash(
    *,
    id_evento: UUID,
    tipo_evento: str,
    id_usuario: UUID | None,
    fecha_evento: datetime,
    descripcion_evento: str,
    datos_anteriores: str | None,
    datos_nuevos: str | None,
    ip_origen: str,
    hash_anterior: str,
) -> str:
    contenido = {
        "id_evento": str(id_evento),
        "tipo_evento": tipo_evento,
        "id_usuario": str(id_usuario) if id_usuario else None,
        "fecha_evento": fecha_evento.isoformat(),
        "descripcion_evento": descripcion_evento,
        "datos_anteriores": datos_anteriores,
        "datos_nuevos": datos_nuevos,
        "ip_origen": ip_origen,
        "hash_anterior": hash_anterior,
    }
    canonico = json.dumps(contenido, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonico.encode("utf-8")).hexdigest()


def hash_de(evento: EventoAuditoria) -> str:
    """Recalcula el hash de un evento con sus campos actuales."""
    return calcular_hash(
        id_evento=evento.id_evento,
        tipo_evento=evento.tipo_evento,
        id_usuario=evento.id_usuario,
        fecha_evento=evento.fecha_evento,
        descripcion_evento=evento.descripcion_evento,
        datos_anteriores=evento.datos_anteriores,
        datos_nuevos=evento.datos_nuevos,
        ip_origen=evento.ip_origen,
        hash_anterior=evento.hash_anterior,
    )


@dataclass(frozen=True)
class ResultadoVerificacion:
    integra: bool
    total_eventos: int
    id_primer_evento_alterado: UUID | None = None


class VerificadorCadena:
    """Revisa los eventos uno a uno (en orden de inserción) sin cargarlos todos en memoria."""

    def __init__(self) -> None:
        self._anterior = HASH_GENESIS
        self._total = 0
        self._alterado: UUID | None = None

    def revisar(self, evento: EventoAuditoria) -> bool:
        """Devuelve False desde el primer evento alterado; los siguientes ya no se revisan."""
        if self._alterado is not None:
            return False
        self._total += 1
        if evento.hash_anterior != self._anterior or hash_de(evento) != evento.hash_evento:
            self._alterado = evento.id_evento
            return False
        self._anterior = evento.hash_evento
        return True

    def resultado(self) -> ResultadoVerificacion:
        return ResultadoVerificacion(self._alterado is None, self._total, self._alterado)


def verificar_cadena(eventos_en_orden: Iterable[EventoAuditoria]) -> ResultadoVerificacion:
    """Comprueba el enlace con el evento anterior y el hash propio de cada evento."""
    verificador = VerificadorCadena()
    for evento in eventos_en_orden:
        if not verificador.revisar(evento):
            break
    return verificador.resultado()
