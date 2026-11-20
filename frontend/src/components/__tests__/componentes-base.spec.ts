import { mount, RouterLinkStub } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import AvisoBanner from '../base/AvisoBanner.vue'
import BotonBase from '../base/BotonBase.vue'
import InsigniaEstado from '../base/InsigniaEstado.vue'
import FichaCasino from '../marca/FichaCasino.vue'

describe('BotonBase', () => {
  it('emite click y aplica variante y tamaño', async () => {
    const boton = mount(BotonBase, {
      props: { variante: 'secundario', tamano: 'lg' },
      slots: { default: 'Comprar fichas' },
    })
    await boton.trigger('click')

    expect(boton.text()).toBe('Comprar fichas')
    expect(boton.classes()).toEqual(expect.arrayContaining(['boton--secundario', 'boton--lg']))
    expect(boton.emitted('click')).toHaveLength(1)
  })

  it('mientras carga queda deshabilitado, anuncia el estado y no emite', async () => {
    const boton = mount(BotonBase, { props: { cargando: true }, slots: { default: 'Ingresar' } })
    await boton.trigger('click')

    expect(boton.attributes('disabled')).toBeDefined()
    expect(boton.attributes('aria-busy')).toBe('true')
    expect(boton.find('.boton__giro').exists()).toBe(true)
    expect(boton.emitted('click')).toBeUndefined()
  })

  it('con "to" se renderiza como enlace', () => {
    const enlace = mount(BotonBase, {
      props: { to: '/' },
      slots: { default: 'Volver' },
      global: { stubs: { RouterLink: RouterLinkStub } },
    })
    expect(enlace.findComponent(RouterLinkStub).props('to')).toBe('/')
  })
})

describe('InsigniaEstado', () => {
  it('muestra texto y tono', () => {
    const insignia = mount(InsigniaEstado, {
      props: { tono: 'exito' },
      slots: { default: 'Operativo' },
    })
    expect(insignia.text()).toBe('Operativo')
    expect(insignia.classes()).toContain('insignia--exito')
  })
})

describe('AvisoBanner', () => {
  it('un aviso de peligro se anuncia como alerta', () => {
    const aviso = mount(AvisoBanner, {
      props: { tono: 'peligro', titulo: 'Sin conexión' },
      slots: { default: 'Detalle', acciones: '<button>Reintentar</button>' },
    })
    expect(aviso.attributes('role')).toBe('alert')
    expect(aviso.text()).toContain('Sin conexión')
    expect(aviso.find('.aviso__acciones button').exists()).toBe(true)
  })

  it('un aviso informativo es un estado', () => {
    expect(mount(AvisoBanner).attributes('role')).toBe('status')
  })
})

describe('FichaCasino', () => {
  it('refleja el tono y el giro', () => {
    const ficha = mount(FichaCasino, { props: { tono: 'peligro', girando: true, tamano: 64 } })
    expect(ficha.classes()).toEqual(expect.arrayContaining(['ficha--peligro', 'ficha--girando']))
    expect(ficha.attributes('width')).toBe('64')
    expect(ficha.findAll('.ficha__muesca')).toHaveLength(8)
  })
})
