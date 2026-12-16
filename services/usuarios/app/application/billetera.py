"""Casos de uso de la billetera: saldo, paquetes, compra (RF-05) y movimientos."""

import uuid
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.application.puertos import (
    Billetera,
    EventoAuditoria,
    FabricaUnidadDeTrabajo,
    PaginaMovimientos,
    Paquete,
    PublicadorAuditoria,
    Reloj,
    Transaccion,
    UnidadDeTrabajo,
    Usuario,
)
from app.domain.billetera import Billetera as SaldoBilletera
from app.domain.billetera import (
    TipoFicha,
    TipoTransaccion,
    inicio_del_dia_ecuador,
    validar_paquete,
    valor_simulado,
    verificar_limite_compras,
)
from app.domain.cuenta import EstadoCuenta
from app.domain.errores import ErrorConflicto, ErrorDominio, ErrorNoEncontrado, ErrorReglaNegocio

TAMANO_MAXIMO_PAGINA = 100


@dataclass(frozen=True)
class EstadoBilletera:
    billetera: Billetera
    compras_hoy: int
    limite_compras: int


@dataclass(frozen=True)
class Comprobante:
    transaccion: Transaccion
    billetera: Billetera
    compras_hoy: int
    limite_compras: int


async def _billetera_de(
    uow: UnidadDeTrabajo, id_usuario: UUID, *, bloquear: bool = False
) -> Billetera:
    billetera = await uow.billeteras.de_usuario(id_usuario, bloquear=bloquear)
    if billetera is None:
        raise ErrorNoEncontrado(
            "Tu cuenta aún no tiene billetera: actívala primero.", codigo="SIN_BILLETERA"
        )
    return billetera


async def _estado(
    uow: UnidadDeTrabajo, usuario_id: UUID, billetera: Billetera, ahora: datetime
) -> tuple[int, int]:
    compras = await uow.transacciones.contar_compras_desde(
        billetera.id_billetera, inicio_del_dia_ecuador(ahora)
    )
    return compras, await uow.limites.limite_compras_diarias(usuario_id, ahora)


class ConsultarSaldo:
    def __init__(self, unidad: FabricaUnidadDeTrabajo, reloj: Reloj) -> None:
        self._unidad = unidad
        self._reloj = reloj

    async def ejecutar(self, id_usuario: UUID) -> EstadoBilletera:
        async with self._unidad() as uow:
            billetera = await _billetera_de(uow, id_usuario)
            compras, limite = await _estado(uow, id_usuario, billetera, self._reloj())
        return EstadoBilletera(billetera, compras, limite)


class ListarPaquetes:
    def __init__(self, unidad: FabricaUnidadDeTrabajo) -> None:
        self._unidad = unidad

    async def ejecutar(self) -> list[Paquete]:
        async with self._unidad() as uow:
            return sorted(await uow.paquetes.activos(), key=lambda p: p.cantidad_fichas)


class ConsultarMovimientos:
    def __init__(self, unidad: FabricaUnidadDeTrabajo) -> None:
        self._unidad = unidad

    async def ejecutar(self, id_usuario: UUID, pagina: int, tamano: int) -> PaginaMovimientos:
        tamano = max(1, min(tamano, TAMANO_MAXIMO_PAGINA))
        async with self._unidad() as uow:
            billetera = await _billetera_de(uow, id_usuario)
            return await uow.transacciones.historial(
                billetera.id_billetera, (max(1, pagina) - 1) * tamano, tamano
            )


class ComprarPaquete:
    """RF-05: compra atómica con bloqueo de fila; tope diario hasta las 00:00 (RN-09)."""

    def __init__(
        self, unidad: FabricaUnidadDeTrabajo, auditoria: PublicadorAuditoria, reloj: Reloj
    ) -> None:
        self._unidad = unidad
        self._auditoria = auditoria
        self._reloj = reloj

    async def ejecutar(self, id_usuario: UUID, id_paquete: UUID, ip_origen: str) -> Comprobante:
        ahora = self._reloj()
        async with self._unidad() as uow:
            billetera = await _billetera_de(uow, id_usuario, bloquear=True)
            usuario = await uow.usuarios.por_id(id_usuario)
            if usuario is None:
                raise ErrorNoEncontrado("El usuario no existe.")
            compras, limite = await _estado(uow, id_usuario, billetera, ahora)
            paquete = await uow.paquetes.por_id(id_paquete)
            try:
                await self._validar(uow, usuario, billetera, paquete, compras, limite, ahora)
            except ErrorDominio as error:
                await self._auditoria.publicar(
                    EventoAuditoria(
                        "compra_rechazada",
                        f"Compra rechazada: {error.mensaje}",
                        ip_origen,
                        id_usuario,
                        datos_nuevos={
                            "motivo": error.codigo,
                            "compras_hoy": compras,
                            "limite": limite,
                        },
                    )
                )
                await uow.confirmar()
                raise
            assert paquete is not None  # noqa: S101 - validado arriba

            anterior = {"saldo_regular": billetera.saldo_regular}
            saldo = SaldoBilletera(billetera.saldo_regular, billetera.saldo_promocional)
            billetera.saldo_regular = saldo.acreditar(TipoFicha.REGULAR, paquete.cantidad_fichas)
            billetera.fecha_actualizacion = ahora
            transaccion = Transaccion(
                id_transaccion=uuid.uuid4(),
                id_billetera=billetera.id_billetera,
                tipo_transaccion=TipoTransaccion.COMPRA,
                tipo_ficha=TipoFicha.REGULAR,
                monto_fichas=paquete.cantidad_fichas,
                saldo_resultante=billetera.saldo_regular,
                fecha_transaccion=ahora,
                valor_simulado=valor_simulado(paquete.cantidad_fichas),
                id_paquete=paquete.id_paquete,
            )
            await uow.billeteras.guardar(billetera)
            await uow.transacciones.agregar(transaccion)
            for porcentaje, accion, evento in (
                (80, "alerta", "alerta_limite"),
                (100, "bloqueo", "bloqueo_limite"),
            ):
                if compras * 100 < limite * porcentaje <= (compras + 1) * 100:
                    id_limite, _ = await uow.limites.limite_con_alertas(
                        id_usuario, "compras_diarias", ahora
                    )
                    await uow.limites.registrar_alerta(id_limite, porcentaje, accion, ahora)
                    await self._auditoria.publicar(
                        EventoAuditoria(
                            evento,
                            f"Consumo de {porcentaje} % del límite diario de compras",
                            ip_origen,
                            id_usuario,
                            datos_nuevos={"tipo": "compras_diarias", "consumo": compras + 1},
                        )
                    )
            await self._auditoria.publicar(
                EventoAuditoria(
                    "compra_fichas",
                    f"Compra de {paquete.cantidad_fichas} fichas "
                    f"por USD {transaccion.valor_simulado}",
                    ip_origen,
                    id_usuario,
                    datos_anteriores=anterior,
                    datos_nuevos={
                        "saldo_regular": billetera.saldo_regular,
                        "monto_fichas": paquete.cantidad_fichas,
                        "valor_simulado": str(transaccion.valor_simulado),
                        "id_transaccion": str(transaccion.id_transaccion),
                    },
                )
            )
            await uow.confirmar()
        return Comprobante(transaccion, billetera, compras + 1, limite)

    @staticmethod
    async def _validar(
        uow: UnidadDeTrabajo,
        usuario: Usuario,
        billetera: Billetera,
        paquete: Paquete | None,
        compras: int,
        limite: int,
        ahora: datetime,
    ) -> None:
        if usuario.estado_cuenta is EstadoCuenta.PAUSADA or await uow.limites.en_pausa(
            usuario.id_usuario, ahora
        ):
            raise ErrorReglaNegocio(
                "Tu cuenta está en pausa: no puedes comprar fichas hasta que termine.",
                codigo="CUENTA_EN_PAUSA",
                regla="RN-13",
            )
        if usuario.estado_cuenta is not EstadoCuenta.ACTIVA:
            raise ErrorReglaNegocio(
                "Solo una cuenta activa puede comprar fichas.",
                codigo="CUENTA_NO_ACTIVA",
                regla="RN-04",
            )
        if paquete is None or not paquete.paquete_activo:
            raise ErrorNoEncontrado(
                "El paquete no está disponible.", codigo="PAQUETE_NO_DISPONIBLE"
            )
        validar_paquete(paquete.cantidad_fichas)
        verificar_limite_compras(compras, limite, ahora)
        tope = await uow.limites.consultar(usuario.id_usuario, "apuesta_diaria", ahora)
        apostado = await uow.transacciones.sumar_apuestas_regulares_desde(
            billetera.id_billetera, inicio_del_dia_ecuador(ahora)
        )
        if apostado >= tope.vigente:
            raise ErrorReglaNegocio(
                "Alcanzaste tu límite diario de apuestas. Solo puedes consultar tu saldo "
                "o canjear fichas hasta las 00:00 de Ecuador.",
                codigo="LIMITE_APUESTAS",
                regla="RN-11",
            )


class CanjearFichas:
    def __init__(
        self, unidad: FabricaUnidadDeTrabajo, auditoria: PublicadorAuditoria, reloj: Reloj
    ) -> None:
        self._unidad = unidad
        self._auditoria = auditoria
        self._reloj = reloj

    async def ejecutar(self, usuario: UUID, id_canje: UUID, cantidad: int, ip: str) -> Transaccion:
        async with self._unidad() as uow:
            billetera = await _billetera_de(uow, usuario, bloquear=True)
            anterior = await uow.transacciones.por_id(id_canje)
            if anterior is not None:
                if (
                    anterior.id_billetera != billetera.id_billetera
                    or anterior.tipo_transaccion is not TipoTransaccion.CANJE
                    or anterior.monto_fichas != cantidad
                ):
                    raise ErrorConflicto("El identificador corresponde a otra operación.")
                return anterior
            cuenta = await uow.usuarios.por_id(usuario)
            if cuenta is None or cuenta.estado_cuenta not in (
                EstadoCuenta.ACTIVA,
                EstadoCuenta.PAUSADA,
            ):
                raise ErrorReglaNegocio("Tu cuenta no puede canjear fichas.", regla="RN-04")
            if cantidad < 100 or cantidad > billetera.saldo_regular:
                raise ErrorReglaNegocio(
                    "Canjea desde 100 fichas y hasta tu saldo regular.",
                    codigo="CANJE_INVALIDO",
                )
            ahora = self._reloj()
            saldo_anterior = billetera.saldo_regular
            billetera.saldo_regular -= cantidad
            billetera.fecha_actualizacion = ahora
            transaccion = Transaccion(
                id_canje,
                billetera.id_billetera,
                TipoTransaccion.CANJE,
                TipoFicha.REGULAR,
                cantidad,
                billetera.saldo_regular,
                ahora,
                valor_simulado(cantidad),
            )
            await uow.billeteras.guardar(billetera)
            await uow.transacciones.agregar(transaccion)
            await self._auditoria.publicar(
                EventoAuditoria(
                    "canje_fichas",
                    f"Canje de {cantidad} fichas regulares",
                    ip,
                    usuario,
                    datos_anteriores={"saldo_regular": saldo_anterior},
                    datos_nuevos={
                        "id_transaccion": str(id_canje),
                        "cantidad_fichas": cantidad,
                        "saldo_regular": billetera.saldo_regular,
                        "valor_simulado": str(transaccion.valor_simulado),
                    },
                )
            )
            await uow.confirmar()
            return transaccion
