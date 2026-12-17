import { http } from './http'

const RUTA = '/usuarios/juego-responsable'

export type TipoLimite = 'compras_diarias' | 'apuesta_diaria' | 'tiempo_sesion'
export type DuracionPausa = '24h' | '7d' | '30d'

export interface LimiteResponsable {
  tipo: TipoLimite
  minimo: number
  maximo: number
  vigente: number
  pendiente: number | null
  desde: string | null
}

interface EstadoResponsable {
  limites: LimiteResponsable[]
  pausa_hasta: string | null
  compras_hoy: number
  apostado_hoy: number
  reinicio_diario: string
}

export async function consultarJuegoResponsable(): Promise<EstadoResponsable> {
  return (await http.get<EstadoResponsable>(RUTA)).data
}

export async function cambiarLimite(tipo: TipoLimite, valor: number): Promise<LimiteResponsable> {
  return (await http.put<LimiteResponsable>(`${RUTA}/limites/${tipo}`, { valor })).data
}

export async function activarPausa(duracion: DuracionPausa): Promise<void> {
  await http.post(`${RUTA}/pausas`, { duracion })
}
