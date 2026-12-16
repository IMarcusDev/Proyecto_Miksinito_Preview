import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import { ErrorApi } from '@/services/http'
import { erroresDe } from '@/utils/errores'
import { formatearFichas, formatearUsd, iniciales } from '@/utils/formato'

import BarraProgreso from '../base/BarraProgreso.vue'
import CampoTexto from '../base/CampoTexto.vue'
import CasillaVerificacion from '../base/CasillaVerificacion.vue'
import EntradaCodigo from '../base/EntradaCodigo.vue'

describe('CampoTexto', () => {
  it('asocia la etiqueta y el error por ARIA', () => {
    const campo = mount(CampoTexto, {
      props: { modelValue: '', etiqueta: 'Cédula', error: 'Revisa la cédula.' },
    })
    const entrada = campo.find('input')

    expect(campo.find('label').attributes('for')).toBe(entrada.attributes('id'))
    expect(entrada.attributes('aria-invalid')).toBe('true')
    expect(entrada.attributes('aria-describedby')).toContain('-error')
    expect(campo.find('[role="alert"]').text()).toBe('Revisa la cédula.')
  })

  it('muestra y oculta la contraseña', async () => {
    const campo = mount(CampoTexto, {
      props: { modelValue: 'x', etiqueta: 'Contraseña', tipo: 'password', ayuda: 'Ayuda' },
    })

    expect(campo.find('input').attributes('type')).toBe('password')
    await campo.find('button').trigger('click')
    expect(campo.find('input').attributes('type')).toBe('text')
    expect(campo.find('button').attributes('aria-pressed')).toBe('true')
  })

  it('actualiza el modelo', async () => {
    const campo = mount(CampoTexto, { props: { modelValue: '', etiqueta: 'Correo' } })
    await campo.find('input').setValue('ana@correo.ec')
    expect(campo.emitted('update:modelValue')?.[0]).toEqual(['ana@correo.ec'])
  })
})

describe('EntradaCodigo', () => {
  it('pegar un código completo lo distribuye y emite completo', async () => {
    const entrada = mount(EntradaCodigo, { props: { modelValue: '', etiqueta: 'Código' } })

    await entrada.findAll('input')[0]?.trigger('paste', {
      clipboardData: { getData: () => '48-29 13' },
    })

    const emitidos = entrada.emitted<[string]>('update:modelValue') ?? []
    expect(emitidos[emitidos.length - 1]).toEqual(['482913'])
    expect(entrada.emitted('completo')?.[0]).toEqual(['482913'])
  })

  it('escribir avanza y Retroceso borra', async () => {
    const entrada = mount(EntradaCodigo, {
      props: {
        modelValue: '12',
        etiqueta: 'Código',
        'onUpdate:modelValue': (v: string) => entrada.setProps({ modelValue: v }),
      },
    })
    const casillas = entrada.findAll('input')

    await casillas[2]?.setValue('3')
    expect(entrada.props('modelValue')).toBe('123')

    await casillas[3]?.trigger('keydown', { key: 'Backspace' })
    expect(entrada.props('modelValue')).toBe('12')

    await casillas[1]?.trigger('keydown', { key: 'Backspace' })
    expect(entrada.props('modelValue')).toBe('1')
    await casillas[0]?.trigger('keydown', { key: 'ArrowRight' })
    await casillas[1]?.trigger('keydown', { key: 'ArrowLeft' })
    await casillas[0]?.setValue('x')
    expect(entrada.props('modelValue')).toBe('1')
  })

  it('marca el error en las casillas', () => {
    const entrada = mount(EntradaCodigo, {
      props: { modelValue: '', etiqueta: 'Código', invalido: true },
    })
    expect(entrada.findAll('[aria-invalid="true"]')).toHaveLength(6)
  })
})

describe('CasillaVerificacion y BarraProgreso', () => {
  it('la casilla emite el valor y muestra el error', async () => {
    const casilla = mount(CasillaVerificacion, {
      props: { modelValue: false, error: 'Obligatorio' },
      slots: { default: 'Acepto' },
    })
    await casilla.find('input').setValue(true)
    expect(casilla.emitted('update:modelValue')?.[0]).toEqual([true])
    expect(casilla.text()).toContain('Obligatorio')
  })

  it.each([
    [1, 'progreso--oro'],
    [2.5, 'progreso--advertencia'],
    [3, 'progreso--peligro'],
  ])('al consumir %s de 3 usa %s', (valor, clase) => {
    const barra = mount(BarraProgreso, {
      props: { valor, maximo: 3, etiqueta: 'Compras', detalle: `${valor} / 3` },
    })
    expect(barra.classes()).toContain(clase)
    expect(barra.find('[role="progressbar"]').attributes('aria-valuetext')).toBe(`${valor} / 3`)
  })
})

describe('utilidades', () => {
  it('formatea fichas y dinero simulado en es-EC', () => {
    expect(formatearFichas(15000)).toBe('15.000')
    expect(formatearUsd('250.00')).toBe('USD 250,00')
    expect(iniciales('ana.torres')).toBe('AT')
  })

  it('ubica el error del servidor en su campo con la regla', () => {
    const error = new ErrorApi('CEDULA_REGISTRADA', 'Ya existe.', 409, 'RN-03')
    expect(erroresDe(error, { CEDULA_REGISTRADA: 'cedula' })).toEqual({
      campos: { cedula: 'Ya existe. (RN-03)' },
      general: null,
    })
  })

  it('los detalles de validación marcan campos y dan un mensaje general', () => {
    const error = new ErrorApi('SOLICITUD_INVALIDA', 'Datos inválidos.', 422, undefined, 'x', [
      { campo: 'body.correo', mensaje: 'inválido' },
    ])
    expect(erroresDe(error, {})).toEqual({
      campos: { correo: 'Revisa este dato.' },
      general: 'Revisa los datos marcados.',
    })
    expect(erroresDe(new Error('x'), {}).general).toBe('Ocurrió un error inesperado.')
  })
})
