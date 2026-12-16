import { http } from './http'

export interface FiltroAuditoria {
  id_usuario?: string
  tipo_evento?: string
  desde?: string
  hasta?: string
}

interface Evento {
  id_evento: string
  tipo_evento: string
  fecha_evento: string
  id_usuario: string | null
  descripcion_evento: string
  ip_origen: string
  datos_anteriores: string | null
  datos_nuevos: string | null
  hash_evento: string
}

interface Pagina {
  total: number
  pagina: number
  tamano: number
  eventos: Evento[]
}

interface Verificacion {
  integra: boolean
  total_eventos: number
  id_primer_evento_alterado: string | null
}

export async function consultarEventos(filtros: FiltroAuditoria, pagina: number): Promise<Pagina> {
  return (
    await http.get<Pagina>('/auditoria/eventos', {
      params: { ...filtros, pagina, tamano: 25 },
    })
  ).data
}

export async function verificarCadena(): Promise<Verificacion> {
  return (await http.get<Verificacion>('/auditoria/verificacion')).data
}

export async function registrarObservacion(evento: string, texto: string): Promise<void> {
  await http.post(`/auditoria/eventos/${evento}/observaciones`, { texto })
}

export async function exportarEventos(
  formato: 'csv' | 'pdf',
  filtros: FiltroAuditoria,
): Promise<void> {
  const { data } = await http.get<Blob>(`/auditoria/reportes/${formato}`, {
    params: filtros,
    responseType: 'blob',
  })
  const url = URL.createObjectURL(data)
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = `auditoria.${formato}`
  enlace.click()
  window.setTimeout(() => URL.revokeObjectURL(url), 1000)
}
