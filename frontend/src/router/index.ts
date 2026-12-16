import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

import { useSesionStore } from '@/stores/sesion'

import { INICIO_POR_ROL, resolverAcceso, tituloDocumento } from './guardias'
import { RUTAS } from './nombres'

export const rutas: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'raiz',
    redirect: () => {
      const sesion = useSesionStore()
      return sesion.rol ? { name: INICIO_POR_ROL[sesion.rol] } : { name: RUTAS.inicioSesion }
    },
  },
  {
    path: '/iniciar-sesion',
    name: RUTAS.inicioSesion,
    component: () => import('@/views/InicioSesionView.vue'),
    meta: { soloVisitante: true, titulo: 'Iniciar sesión' },
  },
  {
    path: '/registro',
    name: RUTAS.registro,
    component: () => import('@/views/RegistroView.vue'),
    meta: { soloVisitante: true, titulo: 'Crear cuenta' },
  },
  {
    path: '/verificacion',
    name: RUTAS.verificacionCuenta,
    component: () => import('@/views/VerificacionView.vue'),
    meta: { publica: true, titulo: 'Verifica tu cuenta' },
  },
  {
    path: '/lobby',
    name: RUTAS.lobby,
    component: () => import('@/views/LobbyView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Lobby' },
  },
  {
    path: '/juegos/tragamonedas',
    name: RUTAS.tragamonedas,
    component: () => import('@/views/TragamonedasView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Tragamonedas' },
  },
  {
    path: '/juegos/ruleta',
    name: RUTAS.ruleta,
    component: () => import('@/views/RuletaView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Ruleta europea' },
  },
  {
    path: '/juegos/blackjack',
    name: RUTAS.blackjack,
    component: () => import('@/views/BlackjackView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Blackjack' },
  },
  {
    path: '/billetera',
    name: RUTAS.billetera,
    component: () => import('@/views/BilleteraView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Billetera' },
  },
  {
    path: '/billetera/canje',
    name: RUTAS.canje,
    component: () => import('@/views/CanjeView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Canjear fichas' },
  },
  {
    path: '/juego-responsable',
    name: RUTAS.juegoResponsable,
    component: () => import('@/views/JuegoResponsableView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Juego responsable' },
  },
  {
    path: '/juego-responsable/limite',
    name: RUTAS.limiteAlcanzado,
    component: () => import('@/views/LimiteAlcanzadoView.vue'),
    meta: { roles: ['jugador'], requiereCuentaActiva: true, titulo: 'Límite alcanzado' },
  },
  {
    path: '/admin/estadisticas',
    name: RUTAS.adminEstadisticas,
    component: () => import('@/views/EstadisticasView.vue'),
    meta: { roles: ['administrador', 'auditor_cumplimiento'], titulo: 'Estadísticas' },
  },
  {
    path: '/admin/usuarios',
    name: RUTAS.adminUsuarios,
    component: () => import('@/views/AdminUsuariosView.vue'),
    meta: { roles: ['administrador'], titulo: 'Jugadores' },
  },
  {
    path: '/admin/juegos',
    name: RUTAS.adminJuegos,
    component: () => import('@/views/AdminJuegosView.vue'),
    meta: { roles: ['administrador'], titulo: 'Configuración de juegos' },
  },
  {
    path: '/admin/auditoria',
    name: RUTAS.adminAuditoria,
    component: () => import('@/views/AuditoriaView.vue'),
    meta: { roles: ['auditor_cumplimiento'], titulo: 'Auditoría' },
  },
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
