import type { SaludSistema } from '@/types/api'

import { http } from './http'

/**
 * Estado de todos los servicios según el gateway.
 * Un 503 también trae el detalle por servicio, así que no se trata como error.
 */
export async function consultarSaludSistema(): Promise<SaludSistema> {
  const respuesta = await http.get<SaludSistema>('/salud', {
    validateStatus: (estado) => estado === 200 || estado === 503,
  })
  return respuesta.data
}
