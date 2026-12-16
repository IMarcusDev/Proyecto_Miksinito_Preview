import { http } from './http'

interface ActividadDia {
  fecha: string
  juego: string
  partidas: number
  apostadas: number
  pagadas: number
}

export type Periodo = '1' | '7' | '30'

interface Resumen {
  usuarios_registrados: number
  fichas_compradas: number
  partidas: ActividadDia[]
  fichas_apostadas: number
  fichas_pagadas: number
  retorno_porcentaje: number | null
  sin_datos: boolean
}

export async function resumen(dias: Periodo): Promise<Resumen> {
  return (await http.get<Resumen>('/estadisticas/resumen', { params: { dias } })).data
}

export interface JugadorResumen {
  id_usuario: string
  nombre_usuario: string
  cedula: string
  estado: string
}

export async function jugadores(buscar: string, pagina: number): Promise<JugadorResumen[]> {
  return (
    await http.get<JugadorResumen[]>('/usuarios/administracion/jugadores', {
      params: { buscar, pagina },
    })
  ).data
}

export type AccionCuenta = 'suspender' | 'reactivar'

export async function cambiarEstado(
  id: string,
  accion: AccionCuenta,
  motivo: string,
): Promise<void> {
  await http.patch(`/usuarios/administracion/jugadores/${id}`, { accion, motivo })
}

export interface JuegoConfigurable {
  id_juego: string
  nombre_juego: string
  version: number
  habilitado: boolean
  apuesta_minima: number
  apuesta_maxima: number
  pagos: { combinacion: string; multiplicador: number; descripcion: string | null }[]
}

export async function juegosConfigurables(): Promise<JuegoConfigurable[]> {
  return (await http.get<JuegoConfigurable[]>('/juegos/catalogo')).data
}

export async function configurarJuego(juego: JuegoConfigurable): Promise<void> {
  await http.put(`/juegos/configuracion/${juego.id_juego}`, {
    version: juego.version,
    habilitado: juego.habilitado,
    apuesta_minima: juego.apuesta_minima,
    apuesta_maxima: juego.apuesta_maxima,
    pagos: Object.fromEntries(juego.pagos.map((pago) => [pago.combinacion, pago.multiplicador])),
  })
}
