/**
 * Consulta periódica de un recurso. Se pausa con la pestaña oculta y se reanuda al volver,
 * para no gastar solicitudes que nadie ve.
 */
import { onBeforeUnmount, onMounted, ref, shallowRef, type Ref, type ShallowRef } from 'vue'

import { ErrorApi, normalizarError } from '@/services/http'

export interface Sondeo<T> {
  datos: ShallowRef<T | null>
  error: ShallowRef<ErrorApi | null>
  cargando: Ref<boolean>
  ultimaActualizacion: Ref<Date | null>
  actualizar: () => Promise<void>
}

export function useSondeo<T>(consultar: () => Promise<T>, intervaloMs: number): Sondeo<T> {
  const datos = shallowRef<T | null>(null)
  const error = shallowRef<ErrorApi | null>(null)
  const cargando = ref(false)
  const ultimaActualizacion = ref<Date | null>(null)
  let temporizador: ReturnType<typeof setInterval> | undefined

  async function actualizar(): Promise<void> {
    if (cargando.value) return
    cargando.value = true
    try {
      datos.value = await consultar()
      error.value = null
    } catch (fallo) {
      error.value = fallo instanceof ErrorApi ? fallo : normalizarError(fallo)
    } finally {
      cargando.value = false
      ultimaActualizacion.value = new Date()
    }
  }

  function iniciar(): void {
    detener()
    temporizador = setInterval(() => void actualizar(), intervaloMs)
  }

  function detener(): void {
    if (temporizador !== undefined) clearInterval(temporizador)
    temporizador = undefined
  }

  function alCambiarVisibilidad(): void {
    if (document.hidden) {
      detener()
    } else {
      void actualizar()
      iniciar()
    }
  }

  onMounted(() => {
    void actualizar()
    iniciar()
    document.addEventListener('visibilitychange', alCambiarVisibilidad)
  })

  onBeforeUnmount(() => {
    detener()
    document.removeEventListener('visibilitychange', alCambiarVisibilidad)
  })

  return { datos, error, cargando, ultimaActualizacion, actualizar }
}
