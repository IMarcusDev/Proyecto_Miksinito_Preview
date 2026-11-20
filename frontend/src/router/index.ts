import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

import { useSesionStore } from '@/stores/sesion'

import { resolverAcceso, tituloDocumento } from './guardias'
import { RUTAS } from './nombres'

export const rutas: RouteRecordRaw[] = [
  // I0: aún no hay pantallas de negocio; la raíz muestra el estado del sistema.
  { path: '/', redirect: { name: RUTAS.estado } },
  {
    path: '/estado',
    name: RUTAS.estado,
    component: () => import('@/views/EstadoSistemaView.vue'),
    meta: { publica: true, titulo: 'Estado del sistema' },
  },
  {
    path: '/acceso-denegado',
    name: RUTAS.accesoDenegado,
    component: () => import('@/views/AccesoDenegadoView.vue'),
    meta: { publica: true, titulo: 'Acceso denegado' },
  },
  {
    path: '/:ruta(.*)*',
    name: RUTAS.noEncontrada,
    component: () => import('@/views/NoEncontradaView.vue'),
    meta: { publica: true, titulo: 'Página no encontrada' },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: rutas,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((destino) => {
  const sesion = useSesionStore()
  return resolverAcceso(destino, {
    estaAutenticado: sesion.estaAutenticado,
    rol: sesion.rol,
    estadoCuenta: sesion.usuario?.estadoCuenta ?? null,
  })
})

router.afterEach((destino) => {
  document.title = tituloDocumento(destino.meta.titulo)
})

export default router
