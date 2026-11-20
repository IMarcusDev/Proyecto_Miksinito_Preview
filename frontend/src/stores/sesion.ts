/**
 * Estado de la sesión. El token de acceso vive solo en memoria (nunca en localStorage)
 * para no exponerlo a scripts inyectados; la renovación por actividad llega en la I1.
 */
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { configurarProveedorToken } from '@/services/http'
import type { Rol, UsuarioSesion } from '@/types/sesion'

export const useSesionStore = defineStore('sesion', () => {
  const usuario = ref<UsuarioSesion | null>(null)
  const token = ref<string | null>(null)

  const estaAutenticado = computed(() => usuario.value !== null && token.value !== null)
  const rol = computed<Rol | null>(() => usuario.value?.rol ?? null)

  function establecerSesion(nuevoUsuario: UsuarioSesion, nuevoToken: string): void {
    usuario.value = nuevoUsuario
    token.value = nuevoToken
  }

  function cerrarSesion(): void {
    usuario.value = null
    token.value = null
  }

  configurarProveedorToken(() => token.value)

  return { usuario, token, estaAutenticado, rol, establecerSesion, cerrarSesion }
})
