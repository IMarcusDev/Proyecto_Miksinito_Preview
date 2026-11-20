/** Tipos de las respuestas del API Gateway (ver contracts/comun). */

/** Cuerpo común de error de todos los servicios. */
export interface CuerpoError {
  codigo: string
  mensaje: string
  regla?: string
  detalles?: { campo: string; mensaje: string }[]
}

export type EstadoServicio = 'ok' | 'degradado' | 'caido'

export interface SaludServicio {
  estado: EstadoServicio
  version: string | null
  dependencias: Record<string, string>
  latencia_ms: number | null
}

/** Respuesta de GET /api/salud. */
export interface SaludSistema {
  estado: 'ok' | 'degradado'
  version_gateway: string
  servicios: Record<string, SaludServicio>
}
