"""Dobles de prueba de ms-usuarios: unidad de trabajo en memoria y servicios simulados."""

import copy
import hashlib
import uuid
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import TracebackType
from typing import ClassVar, Self
from uuid import UUID

from app.application.puertos import (
    Billetera,
    CodigoActivacion,
    EventoAuditoria,
    LimiteResponsable,
    PaginaMovimientos,
    Paquete,
    Persona,
    ResultadoIdentidad,
    TokenEmitido,
    Transaccion,
    Usuario,
)
from app.application.seguridad import Rol
from app.domain.billetera import TipoFicha, TipoTransaccion
from app.domain.cuenta import EstadoCuenta
from app.domain.errores import ErrorServicioExterno

INICIO = datetime(2026, 11, 20, 17, 0, tzinfo=UTC)  # 12:00 en Ecuador


class Reloj:
    def __init__(self, ahora: datetime = INICIO) -> None:
        self.ahora = ahora

    def __call__(self) -> datetime:
        return self.ahora

    def avanzar(self, **delta: float) -> None:
        self.ahora += timedelta(**delta)


@dataclass
class Datos:
    """Estado persistido; cada unidad de trabajo trabaja sobre una copia (todo o nada)."""

    personas: dict[UUID, Persona] = field(default_factory=dict)
    usuarios: dict[UUID, Usuario] = field(default_factory=dict)
    codigos: dict[UUID, CodigoActivacion] = field(default_factory=dict)
    billeteras: dict[UUID, Billetera] = field(default_factory=dict)
    transacciones: list[Transaccion] = field(default_factory=list)
    paquetes: dict[UUID, Paquete] = field(default_factory=dict)
    limite_compras: int = 3
    pausados: set[UUID] = field(default_factory=set)


class _Repos:
    def __init__(self, datos: Datos) -> None:
        self.d = datos


class RepoPersonas(_Repos):
    async def existe_cedula(self, cedula_hash: str) -> bool:
        return any(p.cedula_hash == cedula_hash for p in self.d.personas.values())

    async def agregar(self, persona: Persona) -> None:
        self.d.personas[persona.id_persona] = persona

    async def por_id(self, id_persona: UUID) -> Persona:
        return self.d.personas[id_persona]

    async def guardar(self, persona: Persona) -> None:
        self.d.personas[persona.id_persona] = persona


class RepoUsuarios(_Repos):
    async def existe_correo(self, correo: str) -> bool:
        return any(u.correo == correo for u in self.d.usuarios.values())

    async def existe_nombre_usuario(self, nombre_usuario: str) -> bool:
        return any(u.nombre_usuario == nombre_usuario for u in self.d.usuarios.values())

    async def por_correo(self, correo: str, *, bloquear: bool = False) -> Usuario | None:
        return next((u for u in self.d.usuarios.values() if u.correo == correo), None)

    async def por_id(self, id_usuario: UUID) -> Usuario | None:
        return self.d.usuarios.get(id_usuario)

    async def estado_para_jugar(
        self, id_usuario: UUID, ahora: datetime
    ) -> tuple[EstadoCuenta | None, bool]:
        usuario = self.d.usuarios.get(id_usuario)
        return (usuario.estado_cuenta if usuario else None, id_usuario in self.d.pausados)

    async def agregar(self, usuario: Usuario) -> None:
        self.d.usuarios[usuario.id_usuario] = usuario

    async def guardar(self, usuario: Usuario) -> None:
        self.d.usuarios[usuario.id_usuario] = usuario

    async def pendientes_de_verificacion(self, limite: int) -> list[Usuario]:
        return [u for u in self.d.usuarios.values() if u.estado_cuenta == "pendiente_verificacion"][
            :limite
        ]


class RepoCodigos(_Repos):
    async def agregar(self, codigo: CodigoActivacion) -> None:
        self.d.codigos[codigo.id_codigo] = codigo

    async def vigente_de(self, id_usuario: UUID) -> CodigoActivacion | None:
        propios = [c for c in self.d.codigos.values() if c.id_usuario == id_usuario]
        return max(propios, key=lambda c: c.fecha_emision, default=None)

    async def guardar(self, codigo: CodigoActivacion) -> None:
        self.d.codigos[codigo.id_codigo] = codigo

    async def invalidar_de(self, id_usuario: UUID) -> None:
        for codigo in self.d.codigos.values():
            if codigo.id_usuario == id_usuario:
                codigo.utilizado = True


class RepoBilleteras(_Repos):
    async def agregar(self, billetera: Billetera) -> None:
        self.d.billeteras[billetera.id_usuario] = billetera

    async def de_usuario(self, id_usuario: UUID, *, bloquear: bool = False) -> Billetera | None:
        return self.d.billeteras.get(id_usuario)

    async def guardar(self, billetera: Billetera) -> None:
        self.d.billeteras[billetera.id_usuario] = billetera


class RepoPaquetes(_Repos):
    async def activos(self) -> list[Paquete]:
        return [p for p in self.d.paquetes.values() if p.paquete_activo]

    async def por_id(self, id_paquete: UUID) -> Paquete | None:
        return self.d.paquetes.get(id_paquete)


class RepoTransacciones(_Repos):
    async def agregar(self, transaccion: Transaccion) -> None:
        self.d.transacciones.append(transaccion)

    async def de_partida(self, id_partida: UUID) -> list[Transaccion]:
        return [t for t in self.d.transacciones if t.id_partida == id_partida]

    async def sumar_apuestas_regulares_desde(self, id_billetera: UUID, desde: datetime) -> int:
        return sum(
            t.monto_fichas
            for t in self.d.transacciones
            if t.id_billetera == id_billetera
            and t.tipo_transaccion == TipoTransaccion.APUESTA
            and t.tipo_ficha == TipoFicha.REGULAR
            and t.fecha_transaccion >= desde
        )

    async def contar_compras_desde(self, id_billetera: UUID, desde: datetime) -> int:
        return sum(
            1
            for t in self.d.transacciones
            if t.id_billetera == id_billetera
            and t.tipo_transaccion == TipoTransaccion.COMPRA
            and t.fecha_transaccion >= desde
        )

    async def existe_bono_para_cedula(self, cedula_hash: str) -> bool:
        personas = {p.id_persona for p in self.d.personas.values() if p.cedula_hash == cedula_hash}
        usuarios = {u.id_usuario for u in self.d.usuarios.values() if u.id_persona in personas}
        billeteras = {
            b.id_billetera for b in self.d.billeteras.values() if b.id_usuario in usuarios
        }
        return any(
            t.tipo_transaccion == TipoTransaccion.BONO and t.id_billetera in billeteras
            for t in self.d.transacciones
        )

    async def historial(
        self, id_billetera: UUID, desplazamiento: int, limite: int
    ) -> PaginaMovimientos:
        propios = [t for t in reversed(self.d.transacciones) if t.id_billetera == id_billetera]
        return PaginaMovimientos(len(propios), propios[desplazamiento : desplazamiento + limite])


class RepoLimites(_Repos):
    async def limite_con_alertas(
        self, id_usuario: UUID, tipo: str, ahora: datetime
    ) -> tuple[UUID, int]:
        return id_usuario, self.d.limite_compras

    async def registrar_alerta(
        self, id_limite: UUID, porcentaje: int, accion: str, ahora: datetime
    ) -> None:
        pass

    async def consultar(self, id_usuario: UUID, tipo: str, ahora: datetime) -> LimiteResponsable:
        return LimiteResponsable(tipo, 100, 5000, 2000)

    async def limite_compras_diarias(self, id_usuario: UUID, ahora: datetime) -> int:
        return self.d.limite_compras

    async def en_pausa(self, id_usuario: UUID, ahora: datetime) -> bool:
        return id_usuario in self.d.pausados


class UnidadEnMemoria:
    """Trabaja sobre una copia de los datos y solo la publica al confirmar."""

    def __init__(self, base: "BaseEnMemoria") -> None:
        self._base = base

    async def __aenter__(self) -> Self:
        self._trabajo = copy.deepcopy(self._base.datos)
        datos = self._trabajo
        self.personas = RepoPersonas(datos)
        self.usuarios = RepoUsuarios(datos)
        self.codigos = RepoCodigos(datos)
        self.billeteras = RepoBilleteras(datos)
        self.paquetes = RepoPaquetes(datos)
        self.transacciones = RepoTransacciones(datos)
        self.limites = RepoLimites(datos)
        return self

    async def __aexit__(
        self,
        tipo: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        return None

    async def confirmar(self) -> None:
        self._base.datos = copy.deepcopy(self._trabajo)


class BaseEnMemoria:
    def __init__(self) -> None:
        self.datos = Datos()
        for cantidad in (500, 1000, 2500, 5000):
            paquete = Paquete(uuid.uuid4(), cantidad, Decimal(cantidad) / 10, True)
            self.datos.paquetes[paquete.id_paquete] = paquete

    def unidad(self) -> UnidadEnMemoria:
        return UnidadEnMemoria(self)

    def paquete(self, cantidad: int) -> UUID:
        return next(
            p.id_paquete for p in self.datos.paquetes.values() if p.cantidad_fichas == cantidad
        )


class AuditoriaEnMemoria:
    def __init__(self) -> None:
        self.eventos: list[EventoAuditoria] = []
        self.fallar = False

    async def publicar(self, evento: EventoAuditoria) -> None:
        if self.fallar:
            raise ErrorServicioExterno("ms-auditoria no responde")
        self.eventos.append(evento)

    def tipos(self) -> list[str]:
        return [e.tipo_evento for e in self.eventos]


class IdentidadSimulada:
    """Cédulas conocidas: 1712345675 (2006-05-14), 1745678902 no responde."""

    REGISTRO: ClassVar[dict[str, date]] = {
        "1712345675": date(2006, 5, 14),
        "1756789010": date(1985, 3, 20),
    }
    SIN_RESPUESTA = "1745678902"

    def __init__(self) -> None:
        self.caido = False

    async def verificar(self, cedula: str, fecha_nacimiento: date) -> ResultadoIdentidad:
        if self.caido or cedula == self.SIN_RESPUESTA:
            raise ErrorServicioExterno("identidad sin respuesta")
        coincide = self.REGISTRO.get(cedula) == fecha_nacimiento
        return ResultadoIdentidad(coincide, None if coincide else "NO_COINCIDE")


class CorreoEnMemoria:
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str]] = []

    async def enviar_codigo(self, correo: str, nombre: str, codigo: str) -> None:
        self.enviados.append((correo, codigo))

    def ultimo_codigo(self, correo: str) -> str:
        return [c for destino, c in self.enviados if destino == correo][-1]


class CifradorReversible:
    def cifrar(self, texto: str) -> str:
        return "cifrado:" + texto[::-1]

    def descifrar(self, cifrado: str) -> str:
        return cifrado.removeprefix("cifrado:")[::-1]

    def hash_cedula(self, cedula: str) -> str:
        return hashlib.sha256(b"cedula:" + cedula.encode()).hexdigest()

    def hash_codigo(self, id_usuario: UUID, codigo: str) -> str:
        return hashlib.sha256(f"{id_usuario}:{codigo}".encode()).hexdigest()


class HasherSimple:
    async def generar(self, contrasena: str) -> str:
        return "hash:" + contrasena

    async def verificar(self, contrasena: str, hash_guardado: str) -> bool:
        return hash_guardado == "hash:" + contrasena


class EmisorSimple:
    def emitir(self, id_usuario: UUID, rol: Rol, ahora: datetime) -> TokenEmitido:
        return TokenEmitido(f"token-{rol}-{id_usuario}", ahora + timedelta(minutes=30))


class TotpSimple:
    """El código válido es el secreto al revés."""

    def nuevo_secreto(self) -> str:
        return "SECRETO123"

    def uri(self, secreto: str, correo: str) -> str:
        return f"otpauth://totp/Casino:{correo}?secret={secreto}"

    def verificar(self, secreto: str, codigo: str, ahora: datetime) -> bool:
        return codigo == secreto[::-1]
