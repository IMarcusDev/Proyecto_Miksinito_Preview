import { flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { ErrorApi } from '@/services/http'
import { consultarSaludSistema } from '@/services/salud'
import type { SaludServicio, SaludSistema } from '@/types/api'

import AccesoDenegadoView from '../AccesoDenegadoView.vue'
import EstadoSistemaView from '../EstadoSistemaView.vue'
import NoEncontradaView from '../NoEncontradaView.vue'

vi.mock('@/services/salud', () => ({ consultarSaludSistema: vi.fn() }))
const consultar = vi.mocked(consultarSaludSistema)

const sano: SaludServicio = { estado: 'ok', version: '0.0.1', dependencias: {}, latencia_ms: 12 }
const conBd: SaludServicio = { ...sano, dependencias: { bd: 'ok' } }

function sistema(cambios: Partial<Record<string, SaludServicio>> = {}): SaludSistema {
  const servicios: Record<string, SaludServicio> = {
    'ms-usuarios': conBd,
    'ms-orquestador': conBd,
    'ms-tragamonedas': sano,
    'ms-ruleta': sano,
    'ms-blackjack': sano,
    'ms-auditoria': conBd,
    'ms-estadisticas': conBd,
    'mock-identidad': sano,
  }
  Object.assign(servicios, cambios)
  const estado = Object.values(servicios).every((s) => s.estado === 'ok') ? 'ok' : 'degradado'
  return { estado, version_gateway: '0.0.1', servicios }
}

const montar = (componente: Parameters<typeof mount>[0]) =>
  mount(componente, { global: { stubs: { RouterLink: RouterLinkStub } } })

describe('EstadoSistemaView', () => {
  afterEach(() => consultar.mockReset())

  it('con todo sano muestra los ocho servicios operativos y la BD conectada', async () => {
    consultar.mockResolvedValue(sistema())
    const vista = montar(EstadoSistemaView)
    await flushPromises()

    expect(vista.find('h1').text()).toBe('Todos los servicios responden')
    expect(vista.findAll('[data-servicio]')).toHaveLength(8)
    expect(vista.findAll('.insignia--exito')).toHaveLength(8)
    expect(vista.find('[data-servicio="ms-usuarios"]').text()).toContain('Conectada')
    expect(vista.text()).toContain('API Gateway versión 0.0.1')
    vista.unmount()
  })

  it('con un servicio caído informa cuántos están operativos', async () => {
    consultar.mockResolvedValue(
      sistema({
        'ms-ruleta': { estado: 'caido', version: null, dependencias: {}, latencia_ms: null },
        'ms-auditoria': { ...conBd, estado: 'degradado', dependencias: { bd: 'error' } },
      }),
    )
    const vista = montar(EstadoSistemaView)
    await flushPromises()

    expect(vista.find('h1').text()).toBe('Algunos servicios no responden')
    expect(vista.text()).toContain('6 de 8 servicios operativos')
    const ruleta = vista.find('[data-servicio="ms-ruleta"]')
    expect(ruleta.text()).toContain('Sin respuesta')
    expect(ruleta.text()).toContain('sin respuesta')
    expect(vista.find('[data-servicio="ms-auditoria"]').text()).toContain('Sin conexión')
    vista.unmount()
  })

  it('sin gateway muestra el error con el identificador de la solicitud', async () => {
    consultar.mockRejectedValue(
      new ErrorApi('SIN_CONEXION', 'No hay conexión con el servidor.', null, undefined, 'abc123'),
    )
    const vista = montar(EstadoSistemaView)
    await flushPromises()

    expect(vista.find('h1').text()).toBe('Sin conexión con la plataforma')
    expect(vista.find('[role="alert"]').text()).toContain('abc123')
    expect(vista.findAll('.insignia--neutro')).toHaveLength(8)
    vista.unmount()
  })

  it('actualiza al pulsar el botón', async () => {
    consultar.mockResolvedValue(sistema())
    const vista = montar(EstadoSistemaView)
    await flushPromises()

    await vista.find('button').trigger('click')
    await flushPromises()

    expect(consultar).toHaveBeenCalledTimes(2)
    vista.unmount()
  })
})

describe('páginas de aviso', () => {
  it('404 ofrece volver al inicio', () => {
    const vista = montar(NoEncontradaView)
    expect(vista.text()).toContain('404')
    expect(vista.findComponent(RouterLinkStub).props('to')).toBe('/')
  })

  it('403 explica que la sección es de otro rol', () => {
    expect(montar(AccesoDenegadoView).text()).toContain('reservada a otro rol')
  })
})
