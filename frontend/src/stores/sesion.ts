/**
 * Sesión del usuario. El token vive en memoria y en sessionStorage (se borra al cerrar la
 * pestaña; nunca en localStorage). Expira a los 30 min sin actividad: la SPA lo renueva solo
 * mientras el usuario interactúa (RF-04).
 */
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { configurarAlExpirarSesion, configurarProveedorToken } from '@/services/http'
import * as api from '@/services/usuarios'
import type { Rol, UsuarioSesion } from '@/types/sesion'
import type { RespuestaAcceso, UsuarioRespuesta } from '@/types/usuarios'

const CLAVE_ALMACEN = 'casino.sesion'

interface SesionGuardada {
  usuario: UsuarioSesion
  token: string
  expira: string
}

export function aUsuarioSesion(usuario: UsuarioRespuesta): UsuarioSesion {
  return {
    idUsuario: usuario.id_usuario,
    nombreUsuario: usuario.nombre_usuario,
    rol: usuario.rol,
    estadoCuenta: usuario.estado_cuenta,
  }
}

export const useSesionStore = defineStore('sesion', () => {
  const usuario = ref<UsuarioSesion | null>(null)
  const token = ref<string | null>(null)
  const expira = ref<Date | null>(null)
  const motivoCierre = ref<'expirada' | null>(null)

  const estaAutenticado = computed(() => usuario.value !== null && token.value !== null)
  const rol = computed<Rol | null>(() => usuario.value?.rol ?? null)

  function establecerSesion(nuevoUsuario: UsuarioSesion, nuevoToken: string, vence?: Date): void {
    usuario.value = nuevoUsuario
    token.value = nuevoToken
    expira.value = vence ?? null
    motivoCierre.value = null
    if (vence) {
      const guardada: SesionGuardada = {
        usuario: nuevoUsuario,
        token: nuevoToken,
        expira: vence.toISOString(),
      }
      sessionStorage.setItem(CLAVE_ALMACEN, JSON.stringify(guardada))
    }
  }

  /** Toma la sesión de una respuesta de inicio de sesión o renovación. */
  function desdeRespuesta(respuesta: RespuestaAcceso): boolean {
    if (!respuesta.token_acceso || !respuesta.usuario || !respuesta.expira_en) return false
    establecerSesion(
      aUsuarioSesion(respuesta.usuario),
      respuesta.token_acceso,
      new Date(respuesta.expira_en),
    )
    return true
  }

  function cerrarSesion(motivo: 'expirada' | null = null): void {
    usuario.value = null
    token.value = null
    expira.value = null
    motivoCierre.value = motivo
    sessionStorage.removeItem(CLAVE_ALMACEN)
  }

  /** Recupera la sesión de la pestaña si el token no venció. */
  function restaurar(ahora: Date = new Date()): void {
    const crudo = sessionStorage.getItem(CLAVE_ALMACEN)
    if (!crudo) return
    try {
      const guardada = JSON.parse(crudo) as SesionGuardada
      const vence = new Date(guardada.expira)
      if (vence > ahora) {
        establecerSesion(guardada.usuario, guardada.token, vence)
        return
      }
    } catch {
      // Dato corrupto: se descarta.
    }
    cerrarSesion()
  }

  async function renovar(): Promise<void> {
    if (!estaAutenticado.value) return
    desdeRespuesta(await api.renovarSesion())
  }

  async function salir(): Promise<void> {
    try {
      if (estaAutenticado.value) await api.cerrarSesion()
    } finally {
      cerrarSesion()
    }
  }

  configurarProveedorToken(() => token.value)
  configurarAlExpirarSesion(() => cerrarSesion('expirada'))

  return {
    usuario,
    token,
    expira,
    motivoCierre,
    estaAutenticado,
    rol,
    establecerSesion,
    desdeRespuesta,
    cerrarSesion,
    restaurar,
    renovar,
    salir,
  }
})
