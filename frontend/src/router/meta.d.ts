import 'vue-router'

import type { Rol } from '@/types/sesion'

declare module 'vue-router' {
  interface RouteMeta {
    /** Accesible sin sesión (visitante y usuarios). */
    publica?: boolean
    /** Solo para visitantes (inicio de sesión, registro): con sesión redirige al inicio del rol. */
    soloVisitante?: boolean
    /** Roles autorizados; si se omite, cualquier usuario autenticado. */
    roles?: Rol[]
    /** Exige estado de cuenta "activa" (una cuenta inactiva no compra ni juega, RN-04). */
    requiereCuentaActiva?: boolean
    /** Título de la pestaña del navegador. */
    titulo?: string
  }
}
