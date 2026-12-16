import { flushPromises, mount, RouterLinkStub } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import type { Component } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { routerKey } from 'vue-router'

import AvisoLimiteApuesta from '@/components/billetera/AvisoLimiteApuesta.vue'
import { ErrorApi, http } from '@/services/http'
import { useBilleteraStore } from '@/stores/billetera'
import { useSesionStore } from '@/stores/sesion'

import AdminJuegosView from '../AdminJuegosView.vue'
import AdminUsuariosView from '../AdminUsuariosView.vue'
import AuditoriaView from '../AuditoriaView.vue'
import CanjeView from '../CanjeView.vue'
import EstadisticasView from '../EstadisticasView.vue'
import JuegoResponsableView from '../JuegoResponsableView.vue'
import LimiteAlcanzadoView from '../LimiteAlcanzadoView.vue'

const get = vi.spyOn(http, 'get')
const post = vi.spyOn(http, 'post')
const put = vi.spyOn(http, 'put')
const patch = vi.spyOn(http, 'patch')
const error = new ErrorApi('SERVICIO_NO_DISPONIBLE', 'Servicio no disponible', 503)
const fecha = '2026-12-16T12:00:00-05:00'
const SALDO = {
  saldo_regular: 14800,
  saldo_promocional: 150,
  saldo_total: 14950,
  compras_hoy: 1,
  limite_compras: 3,
  fecha_actualizacion: fecha,
}

function vista(componente: Component) {
  return mount(componente, {
    global: { stubs: { RouterLink: RouterLinkStub }, provide: { [routerKey]: { push: vi.fn() } } },
  })
}

beforeEach(() => {
  setActivePinia(createPinia())
  for (const metodo of [get, post, put, patch]) metodo.mockReset()
  useBilleteraStore().saldo = SALDO
  useSesionStore().establecerSesion(
    { idUsuario: 'u-1', nombreUsuario: 'Ana', rol: 'administrador', estadoCuenta: 'activa' },
    't',
  )
})

describe('Juego responsable y canje', () => {
  it('muestra el aumento pendiente y conserva la pausa confirmada', async () => {
    let pausado = false
    let pendiente = false
    get.mockImplementation(async () => ({
      data: {
        limites: [
          {
            tipo: 'compras_diarias',
            minimo: 1,
            maximo: 5,
            vigente: 3,
            pendiente: null,
            desde: null,
          },
          {
            tipo: 'apuesta_diaria',
            minimo: 100,
            maximo: 5000,
            vigente: 2000,
            pendiente: pendiente ? 3000 : null,
            desde: pendiente ? fecha : null,
          },
          {
            tipo: 'tiempo_sesion',
            minimo: 30,
            maximo: 240,
            vigente: 120,
            pendiente: null,
            desde: null,
          },
        ],
        compras_hoy: 1,
        apostado_hoy: pausado ? 2000 : 1600,
        pausa_hasta: pausado ? fecha : null,
      },
    }))
    put.mockImplementation(async () => {
      pendiente = true
      return { data: {} }
    })
    post.mockImplementation(async () => {
      pausado = true
      return { data: {} }
    })
    const pagina = vista(JuegoResponsableView)
    await flushPromises()
    expect(pagina.text()).toContain('80 %')
    await pagina.get('#apuesta_diaria').setValue(3000)
    await pagina.get('form:has(#apuesta_diaria)').trigger('submit')
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/usuarios/juego-responsable/limites/apuesta_diaria', {
      valor: 3000,
    })
    expect(pagina.text()).toContain('Cambio a 3000')
    await pagina.get('#duracion-pausa').setValue('7d')
    await pagina.get('input[type="checkbox"]').setValue(true)
    await pagina.get('form:has(#duracion-pausa)').trigger('submit')
    await flushPromises()
    expect(post).toHaveBeenCalledWith('/usuarios/juego-responsable/pausas', { duracion: '7d' })
    expect(pagina.text()).toContain('Tu pausa termina')
    expect(pagina.text()).toContain('Alcanzaste tu límite')
    expect(vista(LimiteAlcanzadoView).text()).toContain('14.800')
  })

  it('reintenta el mismo canje y muestra el comprobante tras confirmar', async () => {
    get.mockResolvedValue({ data: SALDO })
    post.mockRejectedValueOnce(error).mockResolvedValueOnce({
      data: {
        id_transaccion: 'canje-1',
        cantidad_fichas: 5000,
        valor_simulado: '500.00',
        saldo_regular: 9800,
        fecha_transaccion: fecha,
      },
    })
    const pagina = vista(CanjeView)
    await pagina.get('#cantidad-canje').setValue(5000)
    await pagina.get('form').trigger('submit')
    await flushPromises()
    expect(pagina.text()).toContain(error.mensaje)
    await pagina.get('form').trigger('submit')
    await flushPromises()
    expect(post.mock.calls[0]).toEqual(post.mock.calls[1])
    expect(pagina.text()).toContain('USD 500,00')
    expect(pagina.text()).toContain('9.800')
    await pagina
      .findAll('button')
      .find((boton) => boton.text() === 'Nuevo canje')
      ?.trigger('click')
    expect(pagina.find('form').exists()).toBe(true)
  })

  it('distingue el 80 %, el tope exacto y un rechazo por límite', async () => {
    const saldo = {
      saldo_regular: 18000,
      saldo_promocional: 0,
      apostado_hoy: 1600,
      limite_apuestas: 2000,
    }
    const aviso = mount(AvisoLimiteApuesta, {
      props: { saldo },
      global: { stubs: { RouterLink: RouterLinkStub } },
    })
    expect(aviso.text()).toContain('80 %')
    await aviso.setProps({ saldo: { ...saldo, apostado_hoy: 2000 } })
    expect(aviso.text()).toContain('Ver saldo y canje')
    await aviso.setProps({ saldo: null, rechazado: true })
    expect(aviso.text()).toContain('Consultar consumo')
  })
})

describe('Panel de gestión', () => {
  it('busca jugadores, suspende con motivo y permite reactivar', async () => {
    const jugador = {
      id_usuario: 'u-1',
      nombre_usuario: 'Ana Torres',
      cedula: '******2345',
      estado: 'activa',
    }
    get.mockResolvedValue({ data: [jugador] })
    patch.mockImplementation(async () => {
      jugador.estado = 'suspendida'
      return { data: {} }
    })
    const pagina = vista(AdminUsuariosView)
    await flushPromises()
    await pagina.get('#buscar-jugador').setValue('2345')
    await pagina.get('form').trigger('submit')
    await flushPromises()
    expect(get).toHaveBeenLastCalledWith('/usuarios/administracion/jugadores', {
      params: { buscar: '2345', pagina: 1 },
    })
    await pagina
      .findAll('button')
      .find((boton) => boton.text() === 'Suspender')
      ?.trigger('click')
    await pagina.get('#motivo-estado').setValue('Validación')
    await pagina.get('form:has(#motivo-estado)').trigger('submit')
    await flushPromises()
    expect(patch).toHaveBeenCalledWith('/usuarios/administracion/jugadores/u-1', {
      accion: 'suspender',
      motivo: 'Validación',
    })
    expect(pagina.text()).toContain('Cuenta suspendida')
    await pagina
      .findAll('button')
      .find((boton) => boton.text() === 'Reactivar')
      ?.trigger('click')
    expect(pagina.text()).toContain('Motivo para reactivar')
    await pagina
      .findAll('button')
      .find((boton) => boton.text() === 'Cancelar')
      ?.trigger('click')
    expect(pagina.find('#motivo-estado').exists()).toBe(false)
  })

  it('publica los cambios como una configuración nueva', async () => {
    const ruleta = {
      id_juego: 'ruleta',
      nombre_juego: 'Ruleta europea',
      version: 1,
      habilitado: true,
      apuesta_minima: 20,
      apuesta_maxima: 1000,
      pagos: [{ combinacion: 'pleno', multiplicador: 36, descripcion: null }],
    }
    get.mockResolvedValue({ data: [ruleta] })
    put.mockImplementation(async () => {
      ruleta.version = 2
      return { data: {} }
    })
    const pagina = vista(AdminJuegosView)
    await flushPromises()
    await pagina.findAll('input[type="number"]')[1]?.setValue(500)
    await pagina.get('form').trigger('submit')
    await flushPromises()
    expect(put).toHaveBeenCalledWith('/juegos/configuracion/ruleta', {
      version: 1,
      habilitado: true,
      apuesta_minima: 20,
      apuesta_maxima: 500,
      pagos: { pleno: 36 },
    })
    expect(pagina.text()).toContain('Versión 2')
    expect(pagina.text()).toContain('Configuración publicada')
  })

  it('muestra estadísticas, un período sin datos y fallos en la consulta', async () => {
    const resumen = {
      usuarios_registrados: 3,
      fichas_compradas: 1500,
      fichas_apostadas: 100,
      fichas_pagadas: 90,
      retorno_porcentaje: 90,
      sin_datos: false,
      partidas: [
        { fecha: '2026-12-16', juego: 'Ruleta', partidas: 3, apostadas: 100, pagadas: 90 },
      ],
    }
    get
      .mockResolvedValueOnce({ data: resumen })
      .mockResolvedValueOnce({ data: { ...resumen, sin_datos: true } })
      .mockRejectedValueOnce(error)
    const pagina = vista(EstadisticasView)
    await flushPromises()
    expect(pagina.text()).toContain('Ruleta · 3 partidas')
    expect(pagina.text()).toContain('90 %')
    await pagina.get('#periodo').setValue('7')
    await flushPromises()
    expect(get).toHaveBeenLastCalledWith('/estadisticas/resumen', { params: { dias: '7' } })
    expect(pagina.text()).toContain('Sin datos')
    await pagina.get('#periodo').setValue('30')
    await flushPromises()
    expect(pagina.text()).toContain(error.mensaje)
  })
})

describe('Auditoría', () => {
  it('filtra, verifica, observa y exporta usando la sesión del auditor', async () => {
    const evento = {
      id_evento: 'e-1',
      tipo_evento: 'alerta_limite',
      fecha_evento: fecha,
      id_usuario: 'u-1',
      descripcion_evento: 'Alerta de consumo',
      ip_origen: '127.0.0.1',
      datos_anteriores: null,
      datos_nuevos: '{"consumo":1600}',
      hash_evento: 'hash',
    }
    get.mockImplementation(async (ruta) => {
      if (ruta.endsWith('verificacion')) return { data: { integra: true, total_eventos: 1 } }
      if (ruta.includes('reportes')) return { data: new Blob(['reporte']) }
      return { data: { pagina: 1, tamano: 25, total: 26, eventos: [evento] } }
    })
    post.mockResolvedValue({ data: {} })
    const crear = URL.createObjectURL
    URL.createObjectURL = vi.fn(() => 'blob:reporte')
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
    const pagina = vista(AuditoriaView)
    await flushPromises()
    expect(pagina.text()).toContain('Alerta de consumo')
    await pagina.get('input[list]').setValue('alerta_limite')
    await pagina.get('input[type="date"]').setValue('2026-12-16')
    await pagina.get('form').trigger('submit')
    await flushPromises()
    const boton = (nombre: string) => pagina.findAll('button').find((b) => b.text() === nombre)
    await boton('Verificar cadena')?.trigger('click')
    await flushPromises()
    expect(pagina.text()).toContain('Cadena íntegra')
    await boton('Añadir observación')?.trigger('click')
    await pagina.get('#observacion').setValue('Revisado')
    await pagina.get('form:has(#observacion)').trigger('submit')
    await flushPromises()
    expect(post).toHaveBeenCalledWith('/auditoria/eventos/e-1/observaciones', { texto: 'Revisado' })
    await boton('Exportar PDF')?.trigger('click')
    await flushPromises()
    expect(get).toHaveBeenLastCalledWith('/auditoria/reportes/pdf', {
      params: { tipo_evento: 'alerta_limite', desde: '2026-12-16T00:00:00-05:00' },
      responseType: 'blob',
    })
    expect(click).toHaveBeenCalledOnce()
    await boton('Siguiente')?.trigger('click')
    await flushPromises()
    expect(get).toHaveBeenLastCalledWith('/auditoria/eventos', {
      params: {
        tipo_evento: 'alerta_limite',
        desde: '2026-12-16T00:00:00-05:00',
        pagina: 2,
        tamano: 25,
      },
    })
    click.mockRestore()
    URL.createObjectURL = crear
  })
})
