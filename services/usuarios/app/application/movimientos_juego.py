"""Movimientos de la saga en una transacción con bloqueo de la billetera."""

from dataclasses import dataclass
from uuid import UUID, uuid4

from app.application.billetera import _billetera_de
from app.application.puertos import (
    EventoAuditoria,
    FabricaUnidadDeTrabajo,
    PublicadorAuditoria,
    Reloj,
    Transaccion,
)
from app.domain.billetera import TipoFicha, TipoTransaccion, inicio_del_dia_ecuador
from app.domain.cuenta import EstadoCuenta
from app.domain.errores import ErrorConflicto, ErrorReglaNegocio


@dataclass(frozen=True)
class MovimientoJuego:
    id_usuario: UUID
    id_partida: UUID
    tipo: TipoTransaccion
    monto: int
    ip_origen: str


@dataclass(frozen=True)
class SaldoJuego:
    saldo_regular: int
    saldo_promocional: int
    apostado_hoy: int
    limite_apuestas: int


def parte_promocional(premio: int, apuesta_promocional: int, apuesta: int) -> int:
    """D-03: redondea hacia abajo y deja el resto del premio en fichas regulares."""
    return premio * apuesta_promocional // apuesta


class RegistrarMovimientoJuego:
    def __init__(
        self, unidad: FabricaUnidadDeTrabajo, auditoria: PublicadorAuditoria, reloj: Reloj
    ) -> None:
        self._unidad = unidad
        self._auditoria = auditoria
        self._reloj = reloj

    async def ejecutar(self, movimiento: MovimientoJuego) -> SaldoJuego:
        m = movimiento
        async with self._unidad() as uow:
            billetera = await _billetera_de(uow, m.id_usuario, bloquear=True)
            ahora = self._reloj()
            transacciones = await uow.transacciones.de_partida(m.id_partida)
            if any(t.id_billetera != billetera.id_billetera for t in transacciones):
                raise ErrorConflicto("La partida pertenece a otra billetera.")
            limite = (await uow.limites.consultar(m.id_usuario, "apuesta_diaria", ahora)).vigente
            apostado = await uow.transacciones.sumar_apuestas_regulares_desde(
                billetera.id_billetera, inicio_del_dia_ecuador(ahora)
            )
            repetidas = [t for t in transacciones if t.tipo_transaccion == m.tipo]
            if repetidas:
                if sum(t.monto_fichas for t in repetidas) != m.monto:
                    raise ErrorConflicto("El monto difiere del movimiento original.")
                return SaldoJuego(
                    billetera.saldo_regular, billetera.saldo_promocional, apostado, limite
                )

            if m.tipo is TipoTransaccion.APUESTA:
                estado, en_pausa = await uow.usuarios.estado_para_jugar(m.id_usuario, ahora)
                if estado is not EstadoCuenta.ACTIVA:
                    raise ErrorReglaNegocio("Solo una cuenta activa puede jugar.", regla="RN-04")
                if en_pausa:
                    raise ErrorReglaNegocio(
                        "Tu cuenta está en pausa.", codigo="CUENTA_EN_PAUSA", regla="RN-13"
                    )
                if m.monto > billetera.saldo_regular + billetera.saldo_promocional:
                    raise ErrorReglaNegocio(
                        "Tu saldo es insuficiente para la apuesta.",
                        codigo="SALDO_INSUFICIENTE",
                        regla="RN-14",
                    )
                promo = min(m.monto, billetera.saldo_promocional)
                signo = -1
                nuevo_consumo = apostado + m.monto - promo
                if apostado >= limite or nuevo_consumo > limite:
                    raise ErrorReglaNegocio(
                        "Alcanzaste el límite diario o la apuesta lo supera. "
                        "El límite se reinicia a las 00:00 de Ecuador.",
                        codigo="LIMITE_APUESTAS",
                        regla="RN-11",
                    )
                for porcentaje, accion, evento in (
                    (80, "alerta", "alerta_limite"),
                    (100, "bloqueo", "bloqueo_limite"),
                ):
                    if apostado * 100 < limite * porcentaje <= nuevo_consumo * 100:
                        id_limite, _ = await uow.limites.limite_con_alertas(
                            m.id_usuario, "apuesta_diaria", ahora
                        )
                        await uow.limites.registrar_alerta(id_limite, porcentaje, accion, ahora)
                        await self._auditoria.publicar(
                            EventoAuditoria(
                                evento,
                                f"Consumo de {porcentaje} % del límite diario de apuestas",
                                m.ip_origen,
                                m.id_usuario,
                                datos_nuevos={
                                    "id_partida": str(m.id_partida),
                                    "consumo": nuevo_consumo,
                                },
                            )
                        )
                apostado = nuevo_consumo
            else:
                promo = self._resolver_abono(m, transacciones)
                signo = 1

            regular = m.monto - promo
            billetera.saldo_promocional += signo * promo
            billetera.saldo_regular += signo * regular
            billetera.fecha_actualizacion = ahora
            await uow.billeteras.guardar(billetera)
            for tipo, monto, saldo in (
                (TipoFicha.PROMOCIONAL, promo, billetera.saldo_promocional),
                (TipoFicha.REGULAR, regular, billetera.saldo_regular),
            ):
                if monto:
                    await uow.transacciones.agregar(
                        Transaccion(
                            uuid4(),
                            billetera.id_billetera,
                            m.tipo,
                            tipo,
                            monto,
                            saldo,
                            ahora,
                            id_partida=m.id_partida,
                        )
                    )
            await self._auditoria.publicar(
                EventoAuditoria(
                    "movimiento_saldo",
                    f"Movimiento de juego: {m.tipo}",
                    m.ip_origen,
                    m.id_usuario,
                    datos_nuevos={
                        "id_partida": str(m.id_partida),
                        "regular": signo * regular,
                        "promocional": signo * promo,
                        "saldo_regular": billetera.saldo_regular,
                        "saldo_promocional": billetera.saldo_promocional,
                    },
                )
            )
            await uow.confirmar()
            return SaldoJuego(
                billetera.saldo_regular, billetera.saldo_promocional, apostado, limite
            )

    @staticmethod
    def _resolver_abono(m: MovimientoJuego, movimientos: list[Transaccion]) -> int:
        if any(t.tipo_transaccion is not TipoTransaccion.APUESTA for t in movimientos):
            raise ErrorConflicto("La partida ya tiene una liquidación.")
        apostado = sum(t.monto_fichas for t in movimientos)
        if apostado == 0:
            raise ErrorConflicto("La partida no tiene un débito registrado.")
        promo = sum(t.monto_fichas for t in movimientos if t.tipo_ficha is TipoFicha.PROMOCIONAL)
        if m.tipo is TipoTransaccion.DEVOLUCION:
            if m.monto != apostado:
                raise ErrorConflicto("La devolución debe coincidir con el débito original.")
            return promo
        return parte_promocional(m.monto, promo, apostado)
