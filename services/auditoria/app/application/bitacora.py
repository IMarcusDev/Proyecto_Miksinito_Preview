"""Casos de uso de la bitácora: registrar, consultar y verificar la cadena (IAuditoria)."""

import uuid
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import UUID

from app.application.seguridad import UsuarioAutenticado
from app.domain.bitacora import (
    EventoAuditoria,
    ResultadoVerificacion,
    VerificadorCadena,
    calcular_hash,
    serializar_datos,
)
from app.domain.catalogo import NOMBRES_EVENTO
from app.domain.errores import ErrorValidacion

LONGITUD_MAXIMA_DESCRIPCION = 500
TAMANO_MAXIMO_PAGINA = 100
type EventoPorEncadenar = tuple[str, Callable[[str], EventoAuditoria]]


@dataclass(frozen=True)
class NuevoEvento:
    tipo_evento: str
    descripcion_evento: str
    ip_origen: str
    id_usuario: UUID | None = None
    datos_anteriores: Mapping[str, Any] | None = None
    datos_nuevos: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class FiltroEventos:
    id_usuario: UUID | None = None
    tipo_evento: str | None = None
    desde: datetime | None = None
    hasta: datetime | None = None

    def como_datos(self) -> dict[str, str]:
        return {k: str(v) for k, v in vars(self).items() if v is not None}


@dataclass(frozen=True)
class PaginaEventos:
    total: int
    eventos: list[EventoAuditoria] = field(default_factory=list)


class RepositorioBitacora(Protocol):
    """Puerto de persistencia de la bitácora (solo inserción)."""

    async def agregar(
        self, tipo: str, construir: Callable[[str], EventoAuditoria]
    ) -> EventoAuditoria:
        """Bloquea la cadena, entrega el hash del último evento a ``construir`` y guarda el
        evento resultante en la misma transacción (encadenamiento seguro ante concurrencia)."""
        ...

    async def agregar_lote(self, eventos: list[EventoPorEncadenar]) -> None: ...

    async def consultar(
        self, filtro: FiltroEventos, desplazamiento: int, limite: int
    ) -> PaginaEventos: ...

    def recorrer_en_orden(self) -> AsyncIterator[EventoAuditoria]: ...


Reloj = Callable[[], datetime]


def ahora_utc() -> datetime:
    return datetime.now(UTC)


class RegistrarEvento:
    """registrarEvento: inserta un evento encadenado. Lo invocan los servicios internos."""

    def __init__(
        self,
        repositorio: RepositorioBitacora,
        reloj: Reloj = ahora_utc,
        generar_id: Callable[[], UUID] = uuid.uuid4,
    ) -> None:
        self._repositorio = repositorio
        self._reloj = reloj
        self._generar_id = generar_id

    async def ejecutar(self, nuevo: NuevoEvento) -> EventoAuditoria:
        tipo, construir = self._preparar(nuevo)
        return await self._repositorio.agregar(tipo, construir)

    async def ejecutar_lote(self, eventos: list[NuevoEvento]) -> None:
        await self._repositorio.agregar_lote([self._preparar(evento) for evento in eventos])

    def _preparar(self, nuevo: NuevoEvento) -> EventoPorEncadenar:
        if nuevo.tipo_evento not in NOMBRES_EVENTO:
            raise ErrorValidacion(
                f"El tipo de evento '{nuevo.tipo_evento}' no existe en el catálogo.",
                codigo="TIPO_EVENTO_DESCONOCIDO",
                regla="RN-20",
            )
        descripcion = nuevo.descripcion_evento.strip()[:LONGITUD_MAXIMA_DESCRIPCION]
        id_evento = self._generar_id()
        fecha = self._reloj()
        anteriores = serializar_datos(nuevo.datos_anteriores)
        nuevos = serializar_datos(nuevo.datos_nuevos)

        def construir(hash_anterior: str) -> EventoAuditoria:
            campos: dict[str, Any] = {
                "id_evento": id_evento,
                "tipo_evento": nuevo.tipo_evento,
                "id_usuario": nuevo.id_usuario,
                "fecha_evento": fecha,
                "descripcion_evento": descripcion,
                "datos_anteriores": anteriores,
                "datos_nuevos": nuevos,
                "ip_origen": nuevo.ip_origen,
                "hash_anterior": hash_anterior,
            }
            return EventoAuditoria(**campos, hash_evento=calcular_hash(**campos))

        return nuevo.tipo_evento, construir


class ConsultarBitacora:
    """consultarBitacora: solo el auditor; cada consulta también queda auditada (RN-21)."""

    def __init__(self, repositorio: RepositorioBitacora, registrar: RegistrarEvento) -> None:
        self._repositorio = repositorio
        self._registrar = registrar

    async def ejecutar(
        self,
        auditor: UsuarioAutenticado,
        filtro: FiltroEventos,
        pagina: int,
        tamano: int,
        ip_origen: str,
    ) -> PaginaEventos:
        tamano = max(1, min(tamano, TAMANO_MAXIMO_PAGINA))
        pagina = max(1, pagina)
        await self._registrar.ejecutar(
            NuevoEvento(
                tipo_evento="consulta_auditoria",
                descripcion_evento="Consulta de la bitácora de auditoría",
                ip_origen=ip_origen,
                id_usuario=UUID(auditor.id_usuario),
                datos_nuevos=filtro.como_datos() | {"pagina": str(pagina)},
            )
        )
        return await self._repositorio.consultar(filtro, (pagina - 1) * tamano, tamano)


class VerificarCadena:
    """verificarCadena: recorre la bitácora y detecta el primer evento alterado."""

    def __init__(self, repositorio: RepositorioBitacora) -> None:
        self._repositorio = repositorio

    async def ejecutar(self) -> ResultadoVerificacion:
        verificador = VerificadorCadena()
        async for evento in self._repositorio.recorrer_en_orden():
            if not verificador.revisar(evento):
                break
        return verificador.resultado()
