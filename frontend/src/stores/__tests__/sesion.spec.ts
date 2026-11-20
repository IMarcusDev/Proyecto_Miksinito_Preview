import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'

import { http } from '@/services/http'

import { useSesionStore } from '../sesion'

const USUARIO = {
  idUsuario: 'u-1',
  nombreUsuario: 'ana',
  rol: 'jugador' as const,
  estadoCuenta: 'activa' as const,
}

describe('store de sesión', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('empieza sin sesión', () => {
    const sesion = useSesionStore()
    expect(sesion.estaAutenticado).toBe(false)
    expect(sesion.rol).toBeNull()
  })

  it('establece y cierra la sesión', () => {
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 'token-1')
    expect(sesion.estaAutenticado).toBe(true)
    expect(sesion.rol).toBe('jugador')

    sesion.cerrarSesion()
    expect(sesion.estaAutenticado).toBe(false)
    expect(sesion.token).toBeNull()
  })

  it('el cliente HTTP adjunta el token de la sesión', async () => {
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 'token-1')
    let cabecera: unknown
    await http.get('/x', {
      adapter: async (config) => {
        cabecera = config.headers.Authorization
        return { data: {}, status: 200, statusText: 'OK', headers: {}, config }
      },
    })
    expect(cabecera).toBe('Bearer token-1')
  })
})
