import { flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { Component } from 'vue'
import { createMemoryHistory, createRouter, type Router } from 'vue-router'

import { rutas } from '@/router'
import { RUTAS } from '@/router/nombres'
import * as billeteraApi from '@/services/billetera'
import { ErrorApi } from '@/services/http'
import * as usuariosApi from '@/services/usuarios'
import { useSesionStore } from '@/stores/sesion'
import type { Saldo } from '@/types/usuarios'

import BilleteraView from '../BilleteraView.vue'
import InicioSesionView from '../InicioSesionView.vue'
import LobbyView from '../LobbyView.vue'
import LayoutGestion from '@/components/layout/LayoutGestion.vue'
import RegistroView from '../RegistroView.vue'
import VerificacionView from '../VerificacionView.vue'

vi.mock('@/services/usuarios', () => ({
  iniciarSesion: vi.fn(),
  registrar: vi.fn(),
  activar: vi.fn(),
  reenviarCodigo: vi.fn().mockResolvedValue(undefined),
  consultarPerfil: vi.fn().mockResolvedValue({ nombres: 'Ana María' }),
  cerrarSesion: vi.fn().mockResolvedValue(undefined),
  renovarSesion: vi.fn(),
}))
vi.mock('@/services/billetera', () => ({
  consultarSaldo: vi.fn(),
  listarPaquetes: vi.fn(),
  comprarPaquete: vi.fn(),
  consultarMovimientos: vi.fn(),
}))

const SALDO: Saldo = {
  saldo_regular: 12500,
  saldo_promocional: 150,
  saldo_total: 12650,
  compras_hoy: 1,
  limite_compras: 3,
  fecha_actualizacion: '2026-11-20T17:00:00Z',
}
const PAQUETES = [500, 1000, 2500, 5000].map((c) => ({
  id_paquete: `p-${c}`,
  cantidad_fichas: c,
  precio_simulado: (c / 10).toFixed(2),
}))
const JUGADOR = {
  idUsuario: 'u-1',
  nombreUsuario: 'ana',
  rol: 'jugador' as const,
  estadoCuenta: 'activa' as const,
}

let router: Router

async function montar(vista: Component, ruta = '/') {
  router = createRouter({ history: createMemoryHistory(), routes: rutas })
  await router.push(ruta)
  const envoltorio = mount(vista, {
    global: { plugins: [router], stubs: { RouterLink: RouterLinkStub } },
  })
  await flushPromises()
  return envoltorio
}

beforeEach(() => {
  setActivePinia(createPinia())
  sessionStorage.clear()
  vi.clearAllMocks()
  for (const simulado of [usuariosApi.iniciarSesion, usuariosApi.registrar, usuariosApi.activar]) {
    vi.mocked(simulado).mockReset()
  }
  vi.mocked(billeteraApi.consultarSaldo).mockResolvedValue(SALDO)
  vi.mocked(billeteraApi.listarPaquetes).mockResolvedValue(PAQUETES)
  vi.mocked(billeteraApi.consultarMovimientos).mockResolvedValue({
    total: 0,
    pagina: 1,
    tamano: 20,
    movimientos: [],
  })
})

describe('J01 Inicio de sesión', () => {
  it('con credenciales correctas inicia sesión y va al lobby', async () => {
    vi.mocked(usuariosApi.iniciarSesion).mockResolvedValue({
      segundo_factor_requerido: false,
      token_acceso: 't',
      expira_en: '2099-01-01T00:00:00Z',
      usuario: {
        id_usuario: 'u-1',
        nombre_usuario: 'ana',
        rol: 'jugador',
        estado_cuenta: 'activa',
      },
    })
    const vista = await montar(InicioSesionView, '/iniciar-sesion')
    const [correo, clave] = vista.findAll('input')
    await correo?.setValue(' ana@correo.ec ')
    await clave?.setValue('Ruleta2026segura')

    await vista.find('form').trigger('submit')
    await flushPromises()

    expect(usuariosApi.iniciarSesion).toHaveBeenCalledWith(
      'ana@correo.ec',
      'Ruleta2026segura',
      undefined,
    )
    expect(router.currentRoute.value.name).toBe(RUTAS.lobby)
  })

  it('el administrador enrola y usa el segundo factor', async () => {
    vi.mocked(usuariosApi.iniciarSesion)
      .mockResolvedValueOnce({
        segundo_factor_requerido: true,
        enrolamiento: { uri: 'otpauth://totp/x', secreto: 'ABCDEFGHIJKLMNOP' },
      })
      .mockResolvedValueOnce({
        segundo_factor_requerido: false,
        token_acceso: 't',
        expira_en: '2099-01-01T00:00:00Z',
        usuario: {
          id_usuario: 'u-2',
          nombre_usuario: 'admin',
          rol: 'administrador',
          estado_cuenta: 'activa',
        },
      })
    const vista = await montar(InicioSesionView, '/iniciar-sesion')
    await vista.find('form').trigger('submit')
    await flushPromises()

    expect(vista.text()).toContain('ABCD EFGH IJKL MNOP')
    await vista.find('form').trigger('submit')
    expect(vista.text()).toContain('6 dígitos')

    await vista
      .findAll('input')[0]
      ?.trigger('paste', { clipboardData: { getData: () => '123456' } })
    await flushPromises()

    expect(usuariosApi.iniciarSesion).toHaveBeenLastCalledWith('', '', '123456')
    await vi.waitFor(() => expect(router.currentRoute.value.name).toBe(RUTAS.adminEstadisticas))
  })

  it('una cuenta pendiente de activación va a verificar', async () => {
    vi.mocked(usuariosApi.iniciarSesion).mockRejectedValue(
      new ErrorApi('CUENTA_PENDIENTE_ACTIVACION', 'Activa tu cuenta.', 403),
    )
    const vista = await montar(InicioSesionView, '/iniciar-sesion?correo=ana@correo.ec')
    await vista.find('form').trigger('submit')
    await flushPromises()

    expect(router.currentRoute.value.name).toBe(RUTAS.verificacionCuenta)
  })

  it('muestra el error del servidor y el aviso de sesión expirada', async () => {
    useSesionStore().cerrarSesion('expirada')
    vi.mocked(usuariosApi.iniciarSesion).mockRejectedValue(
      new ErrorApi('CUENTA_BLOQUEADA', 'Tu cuenta está bloqueada hasta las 12:15.', 403, 'RNF-02'),
    )
    const vista = await montar(InicioSesionView, '/iniciar-sesion')
    expect(vista.text()).toContain('30 minutos sin actividad')

    await vista.find('form').trigger('submit')
    await flushPromises()

    expect(vista.find('[role="alert"]').text()).toContain('bloqueada hasta las 12:15')
  })
})

describe('J02 Registro', () => {
  async function completar(vista: Awaited<ReturnType<typeof montar>>) {
    const valores = [
      'Ana',
      'Torres',
      '1712345675',
      '2006-05-14',
      'ana@correo.ec',
      'anatorres',
      'Ruleta2026segura',
      'Ruleta2026segura',
    ]
    const entradas = vista.findAll('input:not([type="checkbox"])')
    for (const [i, valor] of valores.entries()) await entradas[i]?.setValue(valor)
    await vista.find('input[type="checkbox"]').setValue(true)
  }

  it('valida el formato antes de enviar', async () => {
    const vista = await montar(RegistroView, '/registro')

    await vista.find('form').trigger('submit')

    expect(usuariosApi.registrar).not.toHaveBeenCalled()
    expect(vista.text()).toContain('La cédula tiene 10 dígitos.')
    expect(vista.text()).toContain('Necesitamos tu consentimiento')
  })

  it('PA-01: un registro aceptado lleva a verificar la cuenta', async () => {
    vi.mocked(usuariosApi.registrar).mockResolvedValue({
      id_usuario: 'u-1',
      estado_cuenta: 'pendiente_activacion',
      mensaje: 'ok',
    })
    const vista = await montar(RegistroView, '/registro')
    await completar(vista)

    await vista.find('form').trigger('submit')
    await flushPromises()

    expect(vi.mocked(usuariosApi.registrar).mock.calls[0]?.[0]).not.toHaveProperty('confirmacion')
    expect(router.currentRoute.value.name).toBe(RUTAS.verificacionCuenta)
    expect(router.currentRoute.value.query.correo).toBe('ana@correo.ec')
  })

  it('PA-02: el rechazo por edad se muestra junto a la fecha con la regla', async () => {
    vi.mocked(usuariosApi.registrar).mockRejectedValue(
      new ErrorApi(
        'MENOR_DE_EDAD',
        'Solo pueden registrarse personas de 18 años o más.',
        422,
        'RN-01',
      ),
    )
    const vista = await montar(RegistroView, '/registro')
    await completar(vista)

    await vista.find('form').trigger('submit')
    await flushPromises()

    expect(vista.text()).toContain('18 años o más. (RN-01)')
  })
})

describe('J02b Verificación', () => {
  it('PA-01: activa la cuenta y muestra el bono', async () => {
    vi.mocked(usuariosApi.activar).mockResolvedValue({
      estado_cuenta: 'activa',
      saldo_promocional: 150,
      bono_acreditado: true,
    })
    const vista = await montar(VerificacionView, '/verificacion?correo=ana@correo.ec')
    expect(vista.text()).toContain('El código vence en 15:00')

    await vista
      .findAll('input')[0]
      ?.trigger('paste', { clipboardData: { getData: () => '482913' } })
    await flushPromises()

    expect(usuariosApi.activar).toHaveBeenCalledWith('ana@correo.ec', '482913')
    expect(vista.text()).toContain('150')
    await vista.find('button').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.name).toBe(RUTAS.inicioSesion)
  })

  it('código incorrecto y reenvío', async () => {
    vi.mocked(usuariosApi.activar).mockRejectedValue(
      new ErrorApi(
        'CODIGO_INCORRECTO',
        'El código no es correcto. Te quedan 4 intentos.',
        422,
        'RN-04',
      ),
    )
    const vista = await montar(
      VerificacionView,
      '/verificacion?correo=ana@correo.ec&estado=pendiente_verificacion',
    )
    expect(vista.text()).toContain('Identidad en verificación')

    await vista.find('form').trigger('submit')
    expect(vista.text()).toContain('Ingresa los 6 dígitos')
    await vista
      .findAll('input')[0]
      ?.trigger('paste', { clipboardData: { getData: () => '000000' } })
    await flushPromises()
    expect(vista.text()).toContain('Te quedan 4 intentos')

    const reenviar = vista.findAll('button').find((b) => b.text() === 'Reenviar código')
    await reenviar?.trigger('click')
    await flushPromises()
    expect(usuariosApi.reenviarCodigo).toHaveBeenCalledWith('ana@correo.ec')
    expect(vista.text()).toContain('Reenviar en 30 s')
  })
})

describe('J03 Lobby y J04 Billetera', () => {
  beforeEach(() => useSesionStore().establecerSesion(JUGADOR, 't'))

  it('el lobby saluda y muestra saldo regular y promocional', async () => {
    const vista = await montar(LobbyView, '/lobby')

    expect(vista.find('h1').text()).toBe('Hola, Ana')
    expect(vista.text()).toContain('12.650')
    expect(vista.text()).toContain('Promocionales')
    expect(vista.findAll('.juego')).toHaveLength(3)
    expect(vista.text()).toContain('1 / 3')
  })

  it('PA-03: comprar 2.500 muestra el comprobante y el saldo nuevo', async () => {
    vi.mocked(billeteraApi.comprarPaquete).mockResolvedValue({
      id_transaccion: 'abcdef12-0000-0000-0000-000000000000',
      cantidad_fichas: 2500,
      valor_simulado: '250.00',
      fecha_transaccion: '2026-11-20T17:00:00Z',
      saldo: { ...SALDO, saldo_regular: 15000, saldo_total: 15150, compras_hoy: 2 },
    })
    const vista = await montar(BilleteraView, '/billetera')
    expect(vista.find('[aria-checked="true"]').text()).toContain('2.500')

    const confirmar = vista.findAll('button').find((b) => b.text() === 'Confirmar compra')
    await confirmar?.trigger('click')
    await flushPromises()

    expect(billeteraApi.comprarPaquete).toHaveBeenCalledWith('p-2500')
    expect(vista.text()).toContain('Compra registrada')
    expect(vista.text()).toContain('USD 250,00')
    expect(vista.text()).toContain('15.000')
    expect(vista.text()).toContain('ABCDEF12')
    expect(billeteraApi.consultarMovimientos).toHaveBeenCalledTimes(2)
  })

  it('muestra apuestas y premios con su signo y permite pasar de página', async () => {
    const movimiento = {
      id_transaccion: 'tx-1',
      tipo_transaccion: 'apuesta' as const,
      tipo_ficha: 'regular' as const,
      monto_fichas: 50,
      saldo_resultante: 12450,
      valor_simulado: null,
      fecha_transaccion: SALDO.fecha_actualizacion,
    }
    vi.mocked(billeteraApi.consultarMovimientos)
      .mockResolvedValueOnce({ total: 21, pagina: 1, tamano: 20, movimientos: [movimiento] })
      .mockResolvedValueOnce({
        total: 21,
        pagina: 2,
        tamano: 20,
        movimientos: [{ ...movimiento, tipo_transaccion: 'premio', monto_fichas: 2500 }],
      })

    const vista = await montar(BilleteraView, '/billetera')
    const historial = vista.get('[aria-labelledby="titulo-movimientos"]')
    expect(historial.text()).toContain('−50')

    await historial
      .findAll('button')
      .find((b) => b.text() === 'Siguiente')
      ?.trigger('click')
    await flushPromises()

    expect(billeteraApi.consultarMovimientos).toHaveBeenLastCalledWith(2)
    expect(historial.text()).toContain('+2.500')
  })

  it('PA-03: con el límite alcanzado se bloquea la compra hasta las 00:00', async () => {
    vi.mocked(billeteraApi.comprarPaquete).mockRejectedValue(
      new ErrorApi(
        'LIMITE_COMPRAS_ALCANZADO',
        'Alcanzaste tu límite. Vuelve a las 00:00.',
        422,
        'RN-09',
      ),
    )
    const vista = await montar(BilleteraView, '/billetera')
    const paquete = vista.findAll('[role="radio"]')[0]
    await paquete?.trigger('click')
    await vista.findAll('[role="radio"]')[0]?.trigger('keydown', { key: 'ArrowRight' })
    expect(vista.find('[aria-checked="true"]').text()).toContain('1.000')

    await vista
      .findAll('button')
      .find((b) => b.text() === 'Confirmar compra')
      ?.trigger('click')
    await flushPromises()

    expect(vista.text()).toContain('Límite diario alcanzado (RN-09)')
    expect(
      vista
        .findAll('button')
        .find((b) => b.text() === 'Confirmar compra')
        ?.attributes('disabled'),
    ).toBeDefined()
  })

  it('el menú de cuenta cierra la sesión', async () => {
    const vista = await montar(LobbyView, '/lobby')
    await vista.find('[aria-controls="menu-cuenta"]').trigger('click')
    await vista.find('#menu-cuenta button').trigger('click')
    await flushPromises()

    expect(useSesionStore().estaAutenticado).toBe(false)
    expect(router.currentRoute.value.name).toBe(RUTAS.inicioSesion)
  })
})

describe('Panel de gestión', () => {
  it('el auditor tiene acceso a su bitácora y puede salir', async () => {
    useSesionStore().establecerSesion(
      { ...JUGADOR, nombreUsuario: 'auditor', rol: 'auditor_cumplimiento' },
      't',
    )
    const vista = await montar(LayoutGestion, '/admin/auditoria')

    expect(vista.text()).toContain('Auditoría')
    expect(vista.text()).not.toContain('Jugadores')
    await vista.find('button').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.name).toBe(RUTAS.inicioSesion)
  })
})
