/** Saldo del jugador. Solo muestra lo que devuelve el servidor (RNF-03). */
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import * as api from '@/services/billetera'
import type { Comprobante, Saldo } from '@/types/usuarios'

export const useBilleteraStore = defineStore('billetera', () => {
  const saldo = ref<Saldo | null>(null)
  const cargando = ref(false)

  const comprasRestantes = computed(() =>
    saldo.value ? Math.max(0, saldo.value.limite_compras - saldo.value.compras_hoy) : 0,
  )
  const limiteAlcanzado = computed(() => saldo.value !== null && comprasRestantes.value === 0)

  async function cargar(): Promise<void> {
    cargando.value = true
    try {
      saldo.value = await api.consultarSaldo()
    } finally {
      cargando.value = false
    }
  }

  async function comprar(idPaquete: string): Promise<Comprobante> {
    const comprobante = await api.comprarPaquete(idPaquete)
    saldo.value = comprobante.saldo
    return comprobante
  }

  function limpiar(): void {
    saldo.value = null
  }

  return { saldo, cargando, comprasRestantes, limiteAlcanzado, cargar, comprar, limpiar }
})
