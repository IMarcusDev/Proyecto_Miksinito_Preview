import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'

import { useSesionStore } from '@/stores/sesion'

import router from '../index'
import { RUTAS } from '../nombres'

const JUGADOR = {
  idUsuario: 'u-1',
  nombreUsuario: 'ana',
  rol: 'jugador' as const,
  estadoCuenta: 'activa' as const,
}

describe('router', () => {
  beforeEach(async () => {
    setActivePinia(createPinia())
    sessionStorage.clear()
    await router.push('/estado')
  })

  it('un visitante en la raíz va al inicio de sesión', async () => {
    await router.push('/')
    expect(router.currentRoute.value.name).toBe(RUTAS.inicioSesion)
    expect(document.title).toBe('Iniciar sesión · Casino Virtual')
  })

  it('un jugador con sesión en la raíz va al lobby', async () => {
    useSesionStore().establecerSesion(JUGADOR, 't')
    await router.push('/')
    expect(router.currentRoute.value.name).toBe(RUTAS.lobby)
  })

  it('un visitante no compra: la billetera pide iniciar sesión', async () => {
    await router.push('/billetera')
    expect(router.currentRoute.value.name).toBe(RUTAS.inicioSesion)
    expect(router.currentRoute.value.query.redirigir).toBe('/billetera')
  })

  it('un jugador no entra al panel del auditor', async () => {
    useSesionStore().establecerSesion(JUGADOR, 't')
    await router.push('/admin/auditoria')
    expect(router.currentRoute.value.name).toBe(RUTAS.accesoDenegado)
  })

  it('una cuenta inactiva no accede al lobby', async () => {
    useSesionStore().establecerSesion({ ...JUGADOR, estadoCuenta: 'pendiente_activacion' }, 't')
    await router.push('/lobby')
    expect(router.currentRoute.value.name).toBe(RUTAS.verificacionCuenta)
  })

  it('una ruta desconocida muestra la página no encontrada', async () => {
    await router.push('/no/existe')
    expect(router.currentRoute.value.name).toBe(RUTAS.noEncontrada)
  })
})
