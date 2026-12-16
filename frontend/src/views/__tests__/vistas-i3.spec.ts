import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { beforeEach, expect, it, vi } from 'vitest'

import { ErrorApi } from '@/services/http'
import * as api from '@/services/juegos'

import BlackjackView from '../BlackjackView.vue'
import RuletaView from '../RuletaView.vue'

vi.mock('@/services/juegos', () => ({
  consultarCatalogo: vi.fn(),
  iniciarSesionJuego: vi.fn(),
  apostar: vi.fn(),
  manoActiva: vi.fn(),
  actuarBlackjack: vi.fn(),
  consultarPartida: vi.fn(),
}))
vi.mock('@/services/billetera', () => ({ consultarSaldo: vi.fn().mockResolvedValue(null) }))

const opciones = {
  global: {
    plugins: [createPinia()],
    stubs: { LayoutJugador: { template: '<main><slot /></main>' } },
  },
}
const saldo = { saldo_regular: 500, saldo_promocional: 25, apostado_hoy: 50, limite_apuestas: 2000 }
const abierta: api.ResultadoApuesta = {
  id_partida: 'mano',
  estado_partida: 'en_curso',
  resultado: null,
  premio: 0,
  saldo,
  revision_mano: 0,
  mano: {
    jugador: ['7♣', 'K♠'],
    banca: ['3♦'],
    puntos_jugador: 17,
    puntos_banca: null,
    desenlace: 'en_curso',
  },
}

function boton(vista: VueWrapper, texto: string) {
  const encontrado = vista.findAll('button').find((elemento) => elemento.text() === texto)
  if (!encontrado) throw new Error(`Botón no encontrado: ${texto}`)
  return encontrado
}

beforeEach(() => {
  vi.resetAllMocks()
  vi.mocked(api.consultarCatalogo).mockResolvedValue([
    {
      id_juego: 'ruleta',
      nombre_juego: 'Ruleta europea',
      tipo_juego: 'mesa',
      habilitado: true,
      apuesta_minima: 20,
      apuesta_maxima: 1000,
      pagos: [],
    },
    {
      id_juego: 'blackjack',
      nombre_juego: 'Blackjack',
      tipo_juego: 'cartas',
      habilitado: true,
      apuesta_minima: 25,
      apuesta_maxima: 800,
      pagos: [],
    },
  ])
  vi.mocked(api.iniciarSesionJuego).mockResolvedValue({
    id_sesion: 'sesion',
    vence_en: '2026-12-17T00:00:00Z',
  })
  vi.mocked(api.manoActiva).mockResolvedValue(null)
})

it('agrupa apuestas de ruleta, retira una y conserva el identificador al reintentar', async () => {
  const vista = mount(RuletaView, opciones)
  await flushPromises()
  const ficha = vista.get('input')
  await ficha.setValue('0')
  await boton(vista, '17').trigger('click')
  expect(vista.text()).toContain('Indica una cantidad entera')
  await ficha.setValue('25')
  await boton(vista, '17').trigger('click')
  await boton(vista, '17').trigger('click')
  await boton(vista, 'Negro').trigger('click')
  await vista.get('[aria-label="Quitar Negro"]').trigger('click')
  await ficha.setValue('1000')
  await boton(vista, 'Negro').trigger('click')
  expect(vista.text()).toContain('El máximo por partida')
  expect(vista.text()).toContain('Total 50 fichas')
  vi.mocked(api.apostar)
    .mockRejectedValueOnce(new ErrorApi('SIN_CONEXION', 'Reintenta', null))
    .mockResolvedValueOnce({
      id_partida: 'r',
      estado_partida: 'cerrada',
      resultado: ['17', 'negro'],
      premio: 1800,
      saldo,
      revision_mano: 0,
      apuestas: [{ tipo: 'pleno', seleccion: '17', monto: 50, premio: 1800 }],
    })
  await boton(vista, 'Girar ruleta').trigger('click')
  await flushPromises()
  await boton(vista, 'Reintentar tirada').trigger('click')
  await flushPromises()
  expect(api.apostar).toHaveBeenCalledTimes(2)
  expect(vi.mocked(api.apostar).mock.calls[0]?.[0]).toEqual(
    vi.mocked(api.apostar).mock.calls[1]?.[0],
  )
  expect(vista.text()).toContain('Salió 17 negro')
  expect(vista.text()).toContain('1.800')
})

it('reanuda una mano, reintenta la misma acción y revela la banca al finalizar', async () => {
  vi.mocked(api.manoActiva).mockResolvedValue(abierta)
  vi.mocked(api.actuarBlackjack)
    .mockRejectedValueOnce(new ErrorApi('SIN_CONEXION', 'Reintenta', null))
    .mockResolvedValueOnce({
      ...abierta,
      estado_partida: 'cerrada',
      premio: 200,
      revision_mano: 1,
      mano: {
        jugador: ['7♣', 'K♠'],
        banca: ['3♦', 'K♦', '3♥', '6♠'],
        puntos_jugador: 17,
        puntos_banca: 22,
        desenlace: 'ganadora',
      },
    })
  const vista = mount(BlackjackView, opciones)
  await flushPromises()
  expect(vista.find('[aria-label="Carta oculta"]').exists()).toBe(true)
  await boton(vista, 'Plantarse').trigger('click')
  await flushPromises()
  await boton(vista, 'Reintentar acción').trigger('click')
  await flushPromises()
  expect(api.actuarBlackjack).toHaveBeenNthCalledWith(1, 'mano', 'plantarse', 0)
  expect(api.actuarBlackjack).toHaveBeenNthCalledWith(2, 'mano', 'plantarse', 0)
  expect(vista.find('[aria-label="Carta oculta"]').exists()).toBe(false)
  expect(vista.text()).toContain('Ganaste la mano')
})

it('reparte y recupera la vista vigente al detectar una acción desactualizada', async () => {
  vi.mocked(api.apostar).mockResolvedValue(abierta)
  vi.mocked(api.actuarBlackjack).mockRejectedValue(
    new ErrorApi('CONFLICTO', 'Mano actualizada', 409),
  )
  vi.mocked(api.consultarPartida).mockResolvedValue({
    ...abierta,
    estado_partida: 'anulada',
    mano: null,
  })
  const vista = mount(BlackjackView, opciones)
  await flushPromises()
  await vista.get('form').trigger('submit')
  await flushPromises()
  expect(api.apostar).toHaveBeenCalledWith(
    expect.objectContaining({ monto: 100, id_juego: 'blackjack' }),
  )
  await boton(vista, 'Pedir carta').trigger('click')
  await flushPromises()
  expect(api.consultarPartida).toHaveBeenCalledWith('mano')
  expect(vista.text()).toContain('Apuesta devuelta')
})
