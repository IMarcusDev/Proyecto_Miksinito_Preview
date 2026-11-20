import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h } from 'vue'

import { ErrorApi } from '@/services/http'

import { useSondeo, type Sondeo } from '../useSondeo'

function montar<T>(consultar: () => Promise<T>, intervalo = 1000) {
  let sondeo!: Sondeo<T>
  const componente = defineComponent({
    setup() {
      sondeo = useSondeo(consultar, intervalo)
      return () => h('div')
    },
  })
  const envoltorio = mount(componente)
  return { envoltorio, sondeo: () => sondeo }
}

function ocultarPestana(oculta: boolean) {
  Object.defineProperty(document, 'hidden', { configurable: true, get: () => oculta })
  document.dispatchEvent(new Event('visibilitychange'))
}

describe('useSondeo', () => {
  beforeEach(() => vi.useFakeTimers())
  afterEach(() => {
    vi.useRealTimers()
    ocultarPestana(false)
  })

  it('consulta al montar y luego en cada intervalo', async () => {
    const consultar = vi.fn().mockResolvedValue('ok')
    const { sondeo } = montar(consultar)
    await flushPromises()

    expect(consultar).toHaveBeenCalledTimes(1)
    expect(sondeo().datos.value).toBe('ok')
    expect(sondeo().ultimaActualizacion.value).toBeInstanceOf(Date)

    await vi.advanceTimersByTimeAsync(2000)
    expect(consultar).toHaveBeenCalledTimes(3)
  })

  it('guarda el error normalizado y conserva los últimos datos', async () => {
    const consultar = vi
      .fn()
      .mockResolvedValueOnce('primero')
      .mockRejectedValueOnce(new ErrorApi('SIN_CONEXION', 'Sin red', null))
      .mockRejectedValueOnce(new Error('otro'))
    const { sondeo } = montar(consultar)
    await flushPromises()
    await vi.advanceTimersByTimeAsync(1000)

    expect(sondeo().error.value?.codigo).toBe('SIN_CONEXION')
    expect(sondeo().datos.value).toBe('primero')

    await vi.advanceTimersByTimeAsync(1000)
    expect(sondeo().error.value?.codigo).toBe('ERROR_DESCONOCIDO')
  })

  it('se pausa con la pestaña oculta y consulta al volver', async () => {
    const consultar = vi.fn().mockResolvedValue('ok')
    montar(consultar)
    await flushPromises()

    ocultarPestana(true)
    await vi.advanceTimersByTimeAsync(5000)
    expect(consultar).toHaveBeenCalledTimes(1)

    ocultarPestana(false)
    await flushPromises()
    expect(consultar).toHaveBeenCalledTimes(2)
  })

  it('deja de consultar al desmontar', async () => {
    const consultar = vi.fn().mockResolvedValue('ok')
    const { envoltorio } = montar(consultar)
    await flushPromises()
    envoltorio.unmount()

    await vi.advanceTimersByTimeAsync(5000)
    expect(consultar).toHaveBeenCalledTimes(1)
  })
})
