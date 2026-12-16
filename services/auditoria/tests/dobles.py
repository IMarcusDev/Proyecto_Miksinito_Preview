"""Dobles de prueba de ms-auditoria."""

import uuid
from collections.abc import AsyncIterator, Callable
from dataclasses import replace

from app.application.bitacora import EventoPorEncadenar, FiltroEventos, PaginaEventos
from app.application.seguridad import UsuarioAutenticado
from app.domain.bitacora import HASH_GENESIS, EventoAuditoria

AUDITOR = UsuarioAutenticado(str(uuid.UUID(int=1)), "auditor_cumplimiento")
ADMINISTRADOR = UsuarioAutenticado(str(uuid.UUID(int=2)), "administrador")
JUGADOR = UsuarioAutenticado(str(uuid.UUID(int=3)), "jugador")
TOKENS = {"auditor": AUDITOR, "admin": ADMINISTRADOR, "jugador": JUGADOR}


class ValidadorPorNombre:
    """El token es el nombre del usuario de prueba."""

    def validar(self, token: str) -> UsuarioAutenticado:
        return TOKENS[token]


class RepositorioEnMemoria:
    """Implementación en memoria del puerto ``RepositorioBitacora``."""

    def __init__(self) -> None:
        self.eventos: list[EventoAuditoria] = []

    async def agregar(
        self, tipo: str, construir: Callable[[str], EventoAuditoria]
    ) -> EventoAuditoria:
        anterior = self.eventos[-1].hash_evento if self.eventos else HASH_GENESIS
        evento = construir(anterior)
        self.eventos.append(evento)
        return evento

    async def agregar_lote(self, eventos: list[EventoPorEncadenar]) -> None:
        for tipo, construir in eventos:
            await self.agregar(tipo, construir)

    async def consultar(
        self, filtro: FiltroEventos, desplazamiento: int, limite: int
    ) -> PaginaEventos:
        seleccion = [
            e
            for e in reversed(self.eventos)
            if (filtro.id_usuario is None or e.id_usuario == filtro.id_usuario)
            and (filtro.tipo_evento is None or e.tipo_evento == filtro.tipo_evento)
            and (filtro.desde is None or e.fecha_evento >= filtro.desde)
            and (filtro.hasta is None or e.fecha_evento <= filtro.hasta)
        ]
        return PaginaEventos(len(seleccion), seleccion[desplazamiento : desplazamiento + limite])

    async def recorrer_en_orden(self) -> AsyncIterator[EventoAuditoria]:
        for evento in self.eventos:
            yield evento

    def alterar(self, indice: int, **cambios: object) -> None:
        """Simula una alteración directa en la base (lo que el trigger impide)."""
        self.eventos[indice] = replace(self.eventos[indice], **cambios)  # type: ignore[arg-type]
