/** Cliente de la billetera del jugador por el gateway. El servidor calcula todo saldo (RNF-03). */
import type { Comprobante, PaginaMovimientos, Paquete, Saldo } from '@/types/usuarios'

import { http } from './http'

export async function consultarSaldo(): Promise<Saldo> {
  return (await http.get<Saldo>('/billetera/saldo')).data
}

export async function listarPaquetes(): Promise<Paquete[]> {
  return (await http.get<Paquete[]>('/billetera/paquetes')).data
}

export async function comprarPaquete(idPaquete: string): Promise<Comprobante> {
  return (await http.post<Comprobante>('/billetera/compras', { id_paquete: idPaquete })).data
}

export async function consultarMovimientos(pagina: number): Promise<PaginaMovimientos> {
  return (await http.get<PaginaMovimientos>('/billetera/movimientos', { params: { pagina } })).data
}

export interface ComprobanteCanje {
  id_transaccion: string
  cantidad_fichas: number
  valor_simulado: string
  saldo_regular: number
  fecha_transaccion: string
}

export async function canjearFichas(id: string, cantidad: number): Promise<ComprobanteCanje> {
  const { data } = await http.post<ComprobanteCanje>('/juegos/canjes', {
    id_canje: id,
    cantidad_fichas: cantidad,
  })
  return data
}
