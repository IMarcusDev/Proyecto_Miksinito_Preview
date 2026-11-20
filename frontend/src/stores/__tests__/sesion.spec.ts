import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h } from 'vue'

import { useRenovacionPorActividad } from '@/composables/useRenovacionPorActividad'
import { http } from '@/services/http'
import * as api from '@/services/usuarios'

import { useBilleteraStore } from '../billetera'
import { useSesionStore } from '../sesion'

vi.mock('@/services/usuarios', () => ({
  renovarSesion: vi.fn(),
  cerrarSesion: vi.fn().mockResolvedValue(undefined),
}))
vi.mock('@/services/billetera', () => ({
  consultarSaldo: vi.fn().mockResolvedValue({
    saldo_regular: 0,
    saldo_promocional: 150,
    saldo_total: 150,
    compras_hoy: 3,
    limite_compras: 3,
    fecha_actualizacion: '2026-11-20T17:00:00Z',
  }),
  comprarPaquete: vi.fn(),
}))

const USUARIO = {
  idUsuario: 'u-1',
  nombreUsuario: 'ana',
  rol: 'jugador' as const,
  estadoCuenta: 'activa' as const,
}
const RESPUESTA = {
  segundo_factor_requerido: false,
  token_acceso: 'token-2',
  expira_en: '2099-01-01T00:00:00Z',
  usuario: {
    id_usuario: 'u-1',
    nombre_usuario: 'ana',
    rol: 'jugador' as const,
    estado_cuenta: 'activa' as const,
  },
}

describe('store de sesión', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    sessionStorage.clear()
  })

  it('empieza sin sesión', () => {
    const sesion = useSesionStore()
    expect(sesion.estaAutenticado).toBe(false)
    expect(sesion.rol).toBeNull()
  })

  it('toma la sesión de la respuesta y la guarda en la pestaña', () => {
    const sesion = useSesionStore()

    expect(sesion.desdeRespuesta(RESPUESTA)).toBe(true)
    expect(sesion.rol).toBe('jugador')
    expect(sessionStorage.getItem('casino.sesion')).toContain('token-2')
    expect(localStorage.length).toBe(0)
  })

  it('una respuesta sin token (segundo factor pendiente) no inicia sesión', () => {
    expect(useSesionStore().desdeRespuesta({ segundo_factor_requerido: true })).toBe(false)
  })

  it('restaura una sesión vigente y descarta una vencida o corrupta', () => {
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 't', new Date('2026-11-20T18:00:00Z'))
    sesion.usuario = null

    sesion.restaurar(new Date('2026-11-20T17:00:00Z'))
    expect(sesion.estaAutenticado).toBe(true)

    sesion.restaurar(new Date('2026-11-20T19:00:00Z'))
    expect(sesion.estaAutenticado).toBe(false)

    sessionStorage.setItem('casino.sesion', '{roto')
    sesion.restaurar()
    expect(sessionStorage.getItem('casino.sesion')).toBeNull()
  })

  it('salir avisa al servidor y limpia la sesión', async () => {
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 't')

    await sesion.salir()

    expect(api.cerrarSesion).toHaveBeenCalled()
    expect(sesion.estaAutenticado).toBe(false)
  })

  it('un 401 con token cierra la sesión como expirada', async () => {
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 'token-1')
    let cabecera: unknown

    await http
      .get('/x', {
        adapter: async (config) => {
          cabecera = config.headers.Authorization
          const { AxiosError } = await import('axios')
          throw new AxiosError('401', 'ERR', config, null, {
            data: { codigo: 'TOKEN_EXPIRADO', mensaje: 'La sesión expiró.' },
            status: 401,
            statusText: '',
            headers: {},
            config,
          })
        },
      })
      .catch(() => undefined)

    expect(cabecera).toBe('Bearer token-1')
    expect(sesion.motivoCierre).toBe('expirada')
    expect(sesion.estaAutenticado).toBe(false)
  })
})

describe('store de billetera', () => {
  beforeEach(() => setActivePinia(createPinia()))

  it('carga el saldo e indica el límite alcanzado', async () => {
    const billetera = useBilleteraStore()

    await billetera.cargar()

    expect(billetera.saldo?.saldo_total).toBe(150)
    expect(billetera.comprasRestantes).toBe(0)
    expect(billetera.limiteAlcanzado).toBe(true)
    billetera.limpiar()
    expect(billetera.saldo).toBeNull()
  })
})

describe('renovación por actividad (RF-04)', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.useFakeTimers()
  })
  afterEach(() => vi.useRealTimers())

  function montar() {
    return mount(
      defineComponent({
        setup() {
          useRenovacionPorActividad(1000)
          return () => h('div')
        },
      }),
    )
  }

  it('renueva solo si hubo actividad', async () => {
    vi.mocked(api.renovarSesion).mockResolvedValue(RESPUESTA)
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 't', new Date('2099-01-01T00:00:00Z'))
    const componente = montar()

    await vi.advanceTimersByTimeAsync(1000)
    expect(api.renovarSesion).not.toHaveBeenCalled()

    window.dispatchEvent(new Event('keydown'))
    await vi.advanceTimersByTimeAsync(1000)
    await flushPromises()
    expect(api.renovarSesion).toHaveBeenCalledTimes(1)
    expect(sesion.token).toBe('token-2')
    componente.unmount()
  })

  it('cierra la sesión vencida por inactividad', async () => {
    const sesion = useSesionStore()
    sesion.establecerSesion(USUARIO, 't', new Date(Date.now() + 500))
    const componente = montar()

    await vi.advanceTimersByTimeAsync(1000)

    expect(sesion.motivoCierre).toBe('expirada')
    componente.unmount()
  })
})
