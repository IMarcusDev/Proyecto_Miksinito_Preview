/**
 * Mantiene viva la sesión solo mientras hay actividad (RF-04: expira a los 30 min de
 * inactividad). Cada ``intervaloMs`` renueva el token si el usuario interactuó desde la última
 * renovación; si el token venció, cierra la sesión y avisa que expiró.
 */
import { onBeforeUnmount, onMounted } from 'vue'

import { useSesionStore } from '@/stores/sesion'

const EVENTOS = ['pointerdown', 'keydown', 'scroll', 'touchstart'] as const

export function useRenovacionPorActividad(intervaloMs = 4 * 60_000): void {
  const sesion = useSesionStore()
  let huboActividad = false
  let temporizador: ReturnType<typeof setInterval> | undefined

  const marcar = (): void => {
    huboActividad = true
  }

  async function revisar(): Promise<void> {
    if (!sesion.estaAutenticado) return
    if (sesion.expira && sesion.expira <= new Date()) {
      sesion.cerrarSesion('expirada')
      return
    }
    if (!huboActividad) return
    huboActividad = false
    try {
      await sesion.renovar()
    } catch {
      // Un 401 ya cierra la sesión desde el cliente HTTP; otros errores se reintentan luego.
    }
  }

  onMounted(() => {
    EVENTOS.forEach((evento) => window.addEventListener(evento, marcar, { passive: true }))
    temporizador = setInterval(() => void revisar(), intervaloMs)
  })

  onBeforeUnmount(() => {
    EVENTOS.forEach((evento) => window.removeEventListener(evento, marcar))
    if (temporizador !== undefined) clearInterval(temporizador)
  })
}
