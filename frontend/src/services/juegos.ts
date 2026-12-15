import { http } from './http'

export interface Juego {
  id_juego: string
  nombre_juego: string
  tipo_juego: string
  habilitado: boolean
  apuesta_minima: number
  apuesta_maxima: number
  pagos: { combinacion: string; multiplicador: number; descripcion: string | null }[]
}

export interface SesionJuego {
  id_sesion: string
  vence_en: string
}

export interface SolicitudApuesta {
  id_partida: string
  id_sesion: string
  id_juego: string
  monto: number
}

export interface ResultadoApuesta {
  id_partida: string
  estado_partida: 'cerrada' | 'anulada'
  resultado: string[] | null
  premio: number
  saldo: {
    saldo_regular: number
    saldo_promocional: number
    apostado_hoy: number
    limite_apuestas: number
  } | null
}

export async function consultarCatalogo(): Promise<Juego[]> {
  return (await http.get<Juego[]>('/juegos/catalogo')).data
}

export async function iniciarSesionJuego(): Promise<SesionJuego> {
  return (await http.post<SesionJuego>('/juegos/sesiones')).data
}

export async function apostar(solicitud: SolicitudApuesta): Promise<ResultadoApuesta> {
  return (await http.post<ResultadoApuesta>('/juegos/apuestas', solicitud)).data
}
