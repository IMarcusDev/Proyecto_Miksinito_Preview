"""Repositorios SQLAlchemy y unidad de trabajo (patrones Repository y Unit of Work)."""

import uuid
from datetime import datetime
from types import TracebackType
from typing import Self, cast
from uuid import UUID

from sqlalchemy import Select, exists, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.sql.elements import ColumnElement

from app.application.puertos import (
    Billetera,
    CodigoActivacion,
    LimiteResponsable,
    PaginaMovimientos,
    Paquete,
    Persona,
    RepositorioBilleteras,
    RepositorioCodigos,
    RepositorioLimites,
    RepositorioPaquetes,
    RepositorioPersonas,
    RepositorioTransacciones,
    RepositorioUsuarios,
    Transaccion,
    Usuario,
)
from app.application.seguridad import Rol
from app.domain.billetera import TipoFicha, TipoTransaccion
from app.domain.cuenta import EstadoCuenta
from app.infrastructure import modelos as m


class _Repo:
    def __init__(self, sesion: AsyncSession) -> None:
        self._s = sesion


# ------------------------------------------------------------------ personas
def _persona(f: m.PersonaModelo) -> Persona:
    return Persona(
        id_persona=f.id_persona,
        cedula_cifrada=f.cedula_cifrada,
        cedula_hash=f.cedula_hash,
        cedula_ultimos4=f.cedula_ultimos4,
        nombres=f.nombres,
        apellidos=f.apellidos,
        fecha_nacimiento_cifrada=f.fecha_nacimiento_cifrada,
        estado_verificacion=f.estado_verificacion,  # type: ignore[arg-type]
        fecha_verificacion=f.fecha_verificacion,
    )


class RepositorioPersonasSql(_Repo):
    async def existe_cedula(self, cedula_hash: str) -> bool:
        consulta = select(exists().where(m.PersonaModelo.cedula_hash == cedula_hash))
        return bool(await self._s.scalar(consulta))

    async def agregar(self, persona: Persona) -> None:
        self._s.add(m.PersonaModelo(**vars(persona)))
        await self._s.flush()

    async def por_id(self, id_persona: UUID) -> Persona:
        return _persona(await self._s.get_one(m.PersonaModelo, id_persona))

    async def guardar(self, persona: Persona) -> None:
        await self._s.merge(m.PersonaModelo(**vars(persona)))


# ------------------------------------------------------------------ usuarios
def _usuario(f: m.UsuarioModelo, rol: str) -> Usuario:
    return Usuario(
        id_usuario=f.id_usuario,
        id_persona=f.id_persona,
        correo=f.correo,
        nombre_usuario=f.nombre_usuario,
        contrasena_hash=f.contrasena_hash,
        estado_cuenta=EstadoCuenta(f.estado_cuenta),
        rol=cast(Rol, rol),
        segundo_factor=f.segundo_factor,
        consentimiento_datos=f.consentimiento_datos,
        fecha_registro=f.fecha_registro,
        intentos_fallidos=f.intentos_fallidos,
        ultimo_acceso=f.ultimo_acceso,
        bloqueo_hasta=f.bloqueo_hasta,
        totp_secreto_cifrado=f.totp_secreto_cifrado,
    )


def _campos_usuario(usuario: Usuario) -> dict[str, object]:
    campos = vars(usuario).copy()
    campos.pop("rol")
    campos["estado_cuenta"] = str(usuario.estado_cuenta)
    return campos


class RepositorioUsuariosSql(_Repo):
    def _con_rol(self) -> Select[m.UsuarioModelo, str]:
        return (
            select(m.UsuarioModelo, m.RolModelo.nombre_rol)
            .join(m.UsuarioRolModelo, m.UsuarioRolModelo.id_usuario == m.UsuarioModelo.id_usuario)
            .join(m.RolModelo, m.RolModelo.id_rol == m.UsuarioRolModelo.id_rol)
            .where(m.UsuarioRolModelo.estado_asignacion == "vigente")
        )

    async def _uno(self, condicion: ColumnElement[bool], bloquear: bool = False) -> Usuario | None:
        consulta = self._con_rol().where(condicion)
        if bloquear:
            consulta = consulta.with_for_update(of=m.UsuarioModelo)
        fila = (await self._s.execute(consulta)).first()
        return _usuario(fila[0], fila[1]) if fila else None

    async def existe_correo(self, correo: str) -> bool:
        return bool(await self._s.scalar(select(exists().where(m.UsuarioModelo.correo == correo))))

    async def existe_nombre_usuario(self, nombre_usuario: str) -> bool:
        consulta = select(exists().where(m.UsuarioModelo.nombre_usuario == nombre_usuario))
        return bool(await self._s.scalar(consulta))

    async def por_correo(self, correo: str, *, bloquear: bool = False) -> Usuario | None:
        return await self._uno(m.UsuarioModelo.correo == correo, bloquear)

    async def por_id(self, id_usuario: UUID) -> Usuario | None:
        return await self._uno(m.UsuarioModelo.id_usuario == id_usuario)

    async def estado_para_jugar(
        self, id_usuario: UUID, ahora: datetime
    ) -> tuple[EstadoCuenta | None, bool]:
        pausa = m.PausaJuegoModelo
        activa = exists().where(
            pausa.id_usuario == id_usuario, pausa.fecha_inicio <= ahora, pausa.fecha_fin > ahora
        )
        fila = (
            await self._s.execute(
                self._con_rol().where(m.UsuarioModelo.id_usuario == id_usuario).add_columns(activa)
            )
        ).first()
        return (EstadoCuenta(fila[0].estado_cuenta), fila[2]) if fila else (None, False)

    async def agregar(self, usuario: Usuario) -> None:
        self._s.add(m.UsuarioModelo(**_campos_usuario(usuario)))
        id_rol = await self._s.scalar(
            select(m.RolModelo.id_rol).where(m.RolModelo.nombre_rol == usuario.rol)
        )
        await self._s.flush()
        self._s.add(
            m.UsuarioRolModelo(
                id_usuario_rol=uuid.uuid4(),
                id_usuario=usuario.id_usuario,
                id_rol=id_rol,
                fecha_asignacion=usuario.fecha_registro,
                estado_asignacion="vigente",
            )
        )
        await self._s.flush()

    async def guardar(self, usuario: Usuario) -> None:
        await self._s.merge(m.UsuarioModelo(**_campos_usuario(usuario)))

    async def pendientes_de_verificacion(self, limite: int) -> list[Usuario]:
        consulta = (
            self._con_rol()
            .where(m.UsuarioModelo.estado_cuenta == EstadoCuenta.PENDIENTE_VERIFICACION)
            .order_by(m.UsuarioModelo.fecha_registro)
            .limit(limite)
        )
        return [_usuario(f[0], f[1]) for f in await self._s.execute(consulta)]


# ------------------------------------------------------------------ códigos
class RepositorioCodigosSql(_Repo):
    async def agregar(self, codigo: CodigoActivacion) -> None:
        self._s.add(m.CodigoActivacionModelo(**vars(codigo)))
        await self._s.flush()

    async def vigente_de(self, id_usuario: UUID) -> CodigoActivacion | None:
        fila = await self._s.scalar(
            select(m.CodigoActivacionModelo)
            .where(m.CodigoActivacionModelo.id_usuario == id_usuario)
            .order_by(m.CodigoActivacionModelo.fecha_emision.desc())
            .limit(1)
            .with_for_update()
        )
        if fila is None:
            return None
        return CodigoActivacion(
            id_codigo=fila.id_codigo,
            id_usuario=fila.id_usuario,
            codigo_hash=fila.codigo_hash,
            fecha_emision=fila.fecha_emision,
            fecha_expiracion=fila.fecha_expiracion,
            intentos_codigo=fila.intentos_codigo,
            utilizado=fila.utilizado,
        )

    async def guardar(self, codigo: CodigoActivacion) -> None:
        await self._s.merge(m.CodigoActivacionModelo(**vars(codigo)))

    async def invalidar_de(self, id_usuario: UUID) -> None:
        await self._s.execute(
            update(m.CodigoActivacionModelo)
            .where(m.CodigoActivacionModelo.id_usuario == id_usuario)
            .values(utilizado=True)
        )


# ------------------------------------------------------------------ billetera
class RepositorioBilleterasSql(_Repo):
    async def agregar(self, billetera: Billetera) -> None:
        self._s.add(m.BilleteraModelo(**vars(billetera)))
        await self._s.flush()

    async def de_usuario(self, id_usuario: UUID, *, bloquear: bool = False) -> Billetera | None:
        consulta = select(m.BilleteraModelo).where(m.BilleteraModelo.id_usuario == id_usuario)
        if bloquear:
            consulta = consulta.with_for_update()
        fila = await self._s.scalar(consulta)
        if fila is None:
            return None
        return Billetera(
            fila.id_billetera,
            fila.id_usuario,
            fila.saldo_regular,
            fila.saldo_promocional,
            fila.fecha_actualizacion,
        )

    async def guardar(self, billetera: Billetera) -> None:
        tabla = m.BilleteraModelo
        await self._s.execute(
            update(tabla)
            .where(tabla.id_billetera == billetera.id_billetera)
            .values(
                saldo_regular=billetera.saldo_regular,
                saldo_promocional=billetera.saldo_promocional,
                fecha_actualizacion=billetera.fecha_actualizacion,
            )
        )


class RepositorioPaquetesSql(_Repo):
    @staticmethod
    def _paquete(f: m.PaqueteFichasModelo) -> Paquete:
        return Paquete(f.id_paquete, f.cantidad_fichas, f.precio_simulado, f.paquete_activo)

    async def activos(self) -> list[Paquete]:
        filas = await self._s.scalars(
            select(m.PaqueteFichasModelo).where(m.PaqueteFichasModelo.paquete_activo)
        )
        return [self._paquete(f) for f in filas]

    async def por_id(self, id_paquete: UUID) -> Paquete | None:
        fila = await self._s.get(m.PaqueteFichasModelo, id_paquete)
        return self._paquete(fila) if fila else None


class RepositorioTransaccionesSql(_Repo):
    async def agregar(self, transaccion: Transaccion) -> None:
        campos = vars(transaccion).copy()
        campos["tipo_transaccion"] = str(transaccion.tipo_transaccion)
        campos["tipo_ficha"] = str(transaccion.tipo_ficha)
        self._s.add(m.TransaccionModelo(**campos))
        await self._s.flush()

    @staticmethod
    def _transaccion(fila: m.TransaccionModelo) -> Transaccion:
        return Transaccion(
            id_transaccion=fila.id_transaccion,
            id_billetera=fila.id_billetera,
            tipo_transaccion=TipoTransaccion(fila.tipo_transaccion),
            tipo_ficha=TipoFicha(fila.tipo_ficha),
            monto_fichas=fila.monto_fichas,
            saldo_resultante=fila.saldo_resultante,
            fecha_transaccion=fila.fecha_transaccion,
            valor_simulado=fila.valor_simulado,
            id_paquete=fila.id_paquete,
            id_partida=fila.id_partida,
        )

    async def de_partida(self, id_partida: UUID) -> list[Transaccion]:
        t = m.TransaccionModelo
        filas = await self._s.scalars(select(t).where(t.id_partida == id_partida))
        return [self._transaccion(fila) for fila in filas]

    async def por_id(self, id_transaccion: UUID) -> Transaccion | None:
        fila = await self._s.get(m.TransaccionModelo, id_transaccion)
        return self._transaccion(fila) if fila is not None else None

    async def sumar_apuestas_regulares_desde(self, id_billetera: UUID, desde: datetime) -> int:
        t = m.TransaccionModelo
        total = await self._s.scalar(
            select(func.sum(t.monto_fichas)).where(
                t.id_billetera == id_billetera,
                t.tipo_transaccion == TipoTransaccion.APUESTA,
                t.tipo_ficha == TipoFicha.REGULAR,
                t.fecha_transaccion >= desde,
            )
        )
        return int(total or 0)

    async def contar_compras_desde(self, id_billetera: UUID, desde: datetime) -> int:
        t = m.TransaccionModelo
        total = await self._s.scalar(
            select(func.count()).where(
                t.id_billetera == id_billetera,
                t.tipo_transaccion == TipoTransaccion.COMPRA,
                t.fecha_transaccion >= desde,
            )
        )
        return int(total or 0)

    async def existe_bono_para_cedula(self, cedula_hash: str) -> bool:
        consulta = select(
            exists()
            .where(m.TransaccionModelo.tipo_transaccion == TipoTransaccion.BONO)
            .where(m.TransaccionModelo.id_billetera == m.BilleteraModelo.id_billetera)
            .where(m.BilleteraModelo.id_usuario == m.UsuarioModelo.id_usuario)
            .where(m.UsuarioModelo.id_persona == m.PersonaModelo.id_persona)
            .where(m.PersonaModelo.cedula_hash == cedula_hash)
        )
        return bool(await self._s.scalar(consulta))

    async def historial(
        self, id_billetera: UUID, desplazamiento: int, limite: int
    ) -> PaginaMovimientos:
        t = m.TransaccionModelo
        total = await self._s.scalar(select(func.count()).where(t.id_billetera == id_billetera))
        filas = await self._s.scalars(
            select(t)
            .where(t.id_billetera == id_billetera)
            .order_by(t.fecha_transaccion.desc(), t.id_transaccion.desc())
            .offset(desplazamiento)
            .limit(limite)
        )
        movimientos = [self._transaccion(fila) for fila in filas]
        return PaginaMovimientos(int(total or 0), movimientos)


class RepositorioLimitesSql(_Repo):
    async def _filas(
        self, id_usuario: UUID, tipo: str
    ) -> tuple[m.ParametroLimiteModelo, m.LimiteJuegoModelo | None]:
        p, lim = m.ParametroLimiteModelo, m.LimiteJuegoModelo
        parametro, limite = (
            await self._s.execute(
                select(p, lim)
                .outerjoin(
                    lim, (lim.id_parametro == p.id_parametro) & (lim.id_usuario == id_usuario)
                )
                .where(p.tipo_limite == tipo)
            )
        ).one()
        return parametro, limite

    @staticmethod
    def _vigente(
        parametro: m.ParametroLimiteModelo, limite: m.LimiteJuegoModelo | None, ahora: datetime
    ) -> LimiteResponsable:
        vigente = parametro.valor_defecto
        pendiente = desde = None
        if limite is not None:
            vigente = limite.valor_limite
            pendiente, desde = limite.valor_pendiente, limite.fecha_vigencia_cambio
            if pendiente is not None and desde is not None and desde <= ahora:
                vigente = pendiente
                pendiente = desde = None
        return LimiteResponsable(
            parametro.tipo_limite,
            parametro.valor_minimo,
            parametro.valor_maximo,
            vigente,
            pendiente,
            desde,
        )

    async def consultar(self, id_usuario: UUID, tipo: str, ahora: datetime) -> LimiteResponsable:
        parametro, fila = await self._filas(id_usuario, tipo)
        return self._vigente(parametro, fila, ahora)

    async def cambiar(self, id_usuario: UUID, limite: LimiteResponsable, ahora: datetime) -> None:
        parametro, fila = await self._filas(id_usuario, limite.tipo)
        if fila is None:
            fila = m.LimiteJuegoModelo(
                id_limite=uuid.uuid4(),
                id_usuario=id_usuario,
                id_parametro=parametro.id_parametro,
            )
            self._s.add(fila)
        fila.valor_limite = limite.vigente
        fila.valor_pendiente = limite.pendiente
        fila.fecha_vigencia_cambio = limite.desde
        fila.fecha_actualizacion = ahora
        await self._s.flush()

    async def limite_con_alertas(
        self, id_usuario: UUID, tipo: str, ahora: datetime
    ) -> tuple[UUID, int]:
        parametro, fila = await self._filas(id_usuario, tipo)
        limite = self._vigente(parametro, fila, ahora)
        if fila is None:
            fila = m.LimiteJuegoModelo(
                id_limite=uuid.uuid4(),
                id_usuario=id_usuario,
                id_parametro=parametro.id_parametro,
                valor_limite=limite.vigente,
                fecha_actualizacion=ahora,
            )
            self._s.add(fila)
            await self._s.flush()
        return fila.id_limite, limite.vigente

    async def registrar_alerta(
        self, id_limite: UUID, porcentaje: int, accion: str, ahora: datetime
    ) -> None:
        self._s.add(
            m.AlertaLimiteModelo(
                id_alerta=uuid.uuid4(),
                id_limite=id_limite,
                porcentaje_consumo=porcentaje,
                accion_aplicada=accion,
                fecha_alerta=ahora,
            )
        )

    async def limite_compras_diarias(self, id_usuario: UUID, ahora: datetime) -> int:
        return (await self.consultar(id_usuario, "compras_diarias", ahora)).vigente

    async def en_pausa(self, id_usuario: UUID, ahora: datetime) -> bool:
        return await self.pausa_hasta(id_usuario, ahora) is not None

    async def pausa_hasta(self, id_usuario: UUID, ahora: datetime) -> datetime | None:
        pausa = m.PausaJuegoModelo
        return await self._s.scalar(
            select(func.max(pausa.fecha_fin)).where(
                pausa.id_usuario == id_usuario, pausa.fecha_inicio <= ahora, pausa.fecha_fin > ahora
            )
        )

    async def iniciar_pausa(
        self, id_usuario: UUID, duracion: str, inicio: datetime, fin: datetime
    ) -> None:
        self._s.add(
            m.PausaJuegoModelo(
                id_pausa=uuid.uuid4(),
                id_usuario=id_usuario,
                duracion=duracion,
                fecha_inicio=inicio,
                fecha_fin=fin,
            )
        )


# ------------------------------------------------------------------ unidad de trabajo
class UnidadDeTrabajoSql:
    """Una sesión (y una transacción) del pool por caso de uso; rollback si no se confirma."""

    personas: RepositorioPersonas
    usuarios: RepositorioUsuarios
    codigos: RepositorioCodigos
    billeteras: RepositorioBilleteras
    paquetes: RepositorioPaquetes
    transacciones: RepositorioTransacciones
    limites: RepositorioLimites

    def __init__(self, fabrica: async_sessionmaker[AsyncSession]) -> None:
        self._fabrica = fabrica

    async def __aenter__(self) -> Self:
        self._sesion = self._fabrica()
        await self._sesion.begin()
        s = self._sesion
        self.personas = RepositorioPersonasSql(s)
        self.usuarios = RepositorioUsuariosSql(s)
        self.codigos = RepositorioCodigosSql(s)
        self.billeteras = RepositorioBilleterasSql(s)
        self.paquetes = RepositorioPaquetesSql(s)
        self.transacciones = RepositorioTransaccionesSql(s)
        self.limites = RepositorioLimitesSql(s)
        return self

    async def __aexit__(
        self,
        tipo: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        if self._sesion.in_transaction():
            await self._sesion.rollback()
        await self._sesion.close()

    async def confirmar(self) -> None:
        await self._sesion.commit()
