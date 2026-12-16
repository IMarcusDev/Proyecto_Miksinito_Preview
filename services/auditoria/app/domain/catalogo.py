"""Catálogo de tipos de evento auditables (semilla de ``tipo_evento``, RN-20 y RF-14)."""

from dataclasses import dataclass
from typing import Final, Literal

Criticidad = Literal["alta", "media", "baja"]


@dataclass(frozen=True)
class TipoEvento:
    nombre_evento: str
    modulo_origen: str
    criticidad: Criticidad


TIPOS_EVENTO: Final[tuple[TipoEvento, ...]] = (
    # Usuarios y acceso (I1)
    TipoEvento("registro_aceptado", "ms-usuarios", "media"),
    TipoEvento("registro_rechazado", "ms-usuarios", "alta"),
    TipoEvento("verificacion_identidad", "ms-usuarios", "media"),
    TipoEvento("codigo_activacion_enviado", "ms-usuarios", "baja"),
    TipoEvento("activacion_fallida", "ms-usuarios", "media"),
    TipoEvento("activacion_cuenta", "ms-usuarios", "media"),
    TipoEvento("acceso_exitoso", "ms-usuarios", "media"),
    TipoEvento("acceso_fallido", "ms-usuarios", "alta"),
    TipoEvento("bloqueo_por_intentos", "ms-usuarios", "alta"),
    TipoEvento("cierre_sesion", "ms-usuarios", "baja"),
    # Billetera (I1, I2, I4)
    TipoEvento("bono_promocional", "ms-usuarios", "media"),
    TipoEvento("compra_fichas", "ms-usuarios", "alta"),
    TipoEvento("compra_rechazada", "ms-usuarios", "media"),
    TipoEvento("canje_fichas", "ms-usuarios", "alta"),
    TipoEvento("movimiento_saldo", "ms-usuarios", "alta"),
    # Juego responsable (I2, I4)
    TipoEvento("alerta_limite", "ms-usuarios", "media"),
    TipoEvento("bloqueo_limite", "ms-usuarios", "alta"),
    TipoEvento("cambio_limite", "ms-usuarios", "media"),
    TipoEvento("pausa_cuenta", "ms-usuarios", "alta"),
    # Juegos (I2, I3)
    TipoEvento("apuesta", "ms-orquestador", "alta"),
    TipoEvento("resultado_partida", "ms-orquestador", "alta"),
    TipoEvento("partida_anulada", "ms-orquestador", "alta"),
    # Administración (I4)
    TipoEvento("suspension_cuenta", "ms-usuarios", "alta"),
    TipoEvento("reactivacion_cuenta", "ms-usuarios", "alta"),
    TipoEvento("cambio_configuracion", "ms-orquestador", "alta"),
    # Auditor y control de acceso (RN-21)
    TipoEvento("consulta_auditoria", "ms-auditoria", "baja"),
    TipoEvento("exportacion_reporte", "ms-auditoria", "media"),
    TipoEvento("observacion_auditoria", "ms-auditoria", "media"),
    TipoEvento("intento_no_autorizado", "ms-auditoria", "alta"),
)

NOMBRES_EVENTO: Final[frozenset[str]] = frozenset(t.nombre_evento for t in TIPOS_EVENTO)
