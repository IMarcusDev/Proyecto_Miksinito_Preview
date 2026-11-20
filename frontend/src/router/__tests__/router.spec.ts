import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'

import router from '../index'
import { RUTAS } from '../nombres'

describe('router', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('la raíz muestra el estado del sistema en la I0', async () => {
    await router.push('/')
    expect(router.currentRoute.value.name).toBe(RUTAS.estado)
    expect(document.title).toBe('Estado del sistema · Casino Virtual')
  })

  it('una ruta desconocida muestra la página no encontrada', async () => {
    await router.push('/no/existe')
    expect(router.currentRoute.value.name).toBe(RUTAS.noEncontrada)
  })

  it('la página de acceso denegado es pública', async () => {
    await router.push('/acceso-denegado')
    expect(router.currentRoute.value.name).toBe(RUTAS.accesoDenegado)
  })
})
