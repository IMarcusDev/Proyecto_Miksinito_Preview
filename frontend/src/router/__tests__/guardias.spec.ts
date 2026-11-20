import { describe, expect, it } from 'vitest'
import type { RouteMeta } from 'vue-router'

import { resolverAcceso, tituloDocumento, type SesionParaGuardia } from '../guardias'
import { RUTAS } from '../nombres'

const VISITANTE: SesionParaGuardia = { estaAutenticado: false, rol: null, estadoCuenta: null }
const JUGADOR: SesionParaGuardia = { estaAutenticado: true, rol: 'jugador', estadoCuenta: 'activa' }
const ADMIN: SesionParaGuardia = {
  estaAutenticado: true,
  rol: 'administrador',
  estadoCuenta: 'activa',
}

const destino = (meta: RouteMeta, fullPath = '/destino') => ({ meta, fullPath })

describe('resolverAcceso', () => {
  it('permite las rutas públicas a cualquiera', () => {
    expect(resolverAcceso(destino({ publica: true }), VISITANTE)).toBe(true)
    expect(resolverAcceso(destino({ publica: true }), JUGADOR)).toBe(true)
  })

  it('envía al visitante al inicio de sesión recordando el destino', () => {
    expect(resolverAcceso(destino({}, '/billetera?x=1'), VISITANTE)).toEqual({
      name: RUTAS.inicioSesion,
      query: { redirigir: '/billetera?x=1' },
    })
  })

  it('un visitante no compra ni juega: las rutas del jugador exigen sesión', () => {
    const lobby = destino({ roles: ['jugador'], requiereCuentaActiva: true })
    expect(resolverAcceso(lobby, VISITANTE)).toMatchObject({ name: RUTAS.inicioSesion })
  })

  it('las rutas solo de visitante redirigen al inicio del rol', () => {
    const registro = destino({ soloVisitante: true })
    expect(resolverAcceso(registro, VISITANTE)).toBe(true)
    expect(resolverAcceso(registro, JUGADOR)).toEqual({ name: RUTAS.lobby })
    expect(resolverAcceso(registro, ADMIN)).toEqual({ name: RUTAS.adminEstadisticas })
    expect(resolverAcceso(registro, { ...ADMIN, rol: 'auditor_cumplimiento' })).toEqual({
      name: RUTAS.adminAuditoria,
    })
  })

  it('rechaza un rol no autorizado (el administrador no consulta la auditoría)', () => {
    const auditoria = destino({ roles: ['auditor_cumplimiento'] })
    expect(resolverAcceso(auditoria, ADMIN)).toEqual({ name: RUTAS.accesoDenegado })
  })

  it('permite el rol autorizado', () => {
    expect(resolverAcceso(destino({ roles: ['administrador'] }), ADMIN)).toBe(true)
  })

  it('una cuenta pendiente de activación va a verificar su cuenta', () => {
    const sesion: SesionParaGuardia = { ...JUGADOR, estadoCuenta: 'pendiente_activacion' }
    expect(resolverAcceso(destino({ requiereCuentaActiva: true }), sesion)).toEqual({
      name: RUTAS.verificacionCuenta,
    })
  })

  it('una cuenta suspendida no accede a pantallas que exigen cuenta activa', () => {
    const sesion: SesionParaGuardia = { ...JUGADOR, estadoCuenta: 'suspendida' }
    expect(resolverAcceso(destino({ requiereCuentaActiva: true }), sesion)).toEqual({
      name: RUTAS.accesoDenegado,
    })
  })
})

describe('tituloDocumento', () => {
  it('compone el título de la pestaña', () => {
    expect(tituloDocumento('Estado del sistema')).toBe('Estado del sistema · Casino Virtual')
    expect(tituloDocumento()).toBe('Casino Virtual')
  })
})
