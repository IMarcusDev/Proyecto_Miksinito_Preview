/**
 * Guardias de navegación por sesión, rol y estado de cuenta (Apéndice E).
 * Función pura: recibe la ruta destino y la sesión, y decide si se permite o a dónde ir.
 * La autorización real siempre ocurre en el servidor; esto solo orienta la navegación.
 */
import type { RouteLocationNormalized, RouteLocationRaw } from 'vue-router'

import type { EstadoCuenta, Rol } from '@/types/sesion'

import { RUTAS } from './nombres'

export interface SesionParaGuardia {
  estaAutenticado: boolean
  rol: Rol | null
  estadoCuenta: EstadoCuenta | null
}

/** Pantalla de inicio de cada rol después de iniciar sesión. */
export const INICIO_POR_ROL: Record<Rol, string> = {
  jugador: RUTAS.lobby,
  administrador: RUTAS.adminEstadisticas,
  auditor_cumplimiento: RUTAS.adminAuditoria,
}

export function resolverAcceso(
  destino: Pick<RouteLocationNormalized, 'meta' | 'fullPath'>,
  sesion: SesionParaGuardia,
): true | RouteLocationRaw {
  const { meta } = destino
  if (meta.publica) {
    return true
  }

  if (meta.soloVisitante) {
    return sesion.estaAutenticado && sesion.rol ? { name: INICIO_POR_ROL[sesion.rol] } : true
  }

  if (!sesion.estaAutenticado || sesion.rol === null) {
    return { name: RUTAS.inicioSesion, query: { redirigir: destino.fullPath } }
  }

  if (meta.roles && !meta.roles.includes(sesion.rol)) {
    return { name: RUTAS.accesoDenegado }
  }

  if (meta.requiereCuentaActiva && sesion.estadoCuenta !== 'activa') {
    return sesion.estadoCuenta === 'pendiente_activacion'
      ? { name: RUTAS.verificacionCuenta }
      : { name: RUTAS.accesoDenegado }
  }

  return true
}

export const TITULO_BASE = 'Casino Virtual'

export function tituloDocumento(titulo?: string): string {
  return titulo ? `${titulo} · ${TITULO_BASE}` : TITULO_BASE
}
