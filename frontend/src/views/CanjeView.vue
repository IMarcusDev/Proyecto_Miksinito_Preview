<script setup lang="ts">
import { computed, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import { canjearFichas, type ComprobanteCanje } from '@/services/billetera'
import { useBilleteraStore } from '@/stores/billetera'
import { erroresDe } from '@/utils/errores'
import { formatearFichas, formatearUsd } from '@/utils/formato'

const billetera = useBilleteraStore()
const cantidad = ref<number>(100)
const comprobante = ref<ComprobanteCanje | null>(null)
const intento = ref<{ id: string; cantidad: number } | null>(null)
const ocupado = ref(false)
const error = ref<string | null>(null)
const saldo = computed(() => billetera.saldo?.saldo_regular ?? 0)

async function confirmar(): Promise<void> {
  error.value = ''
  ocupado.value = true
  try {
    if (intento.value?.cantidad !== cantidad.value) {
      intento.value = { id: crypto.randomUUID(), cantidad: cantidad.value }
    }
    comprobante.value = await canjearFichas(intento.value.id, intento.value.cantidad)
    intento.value = null
    void billetera.cargar().catch(() => undefined)
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupado.value = false
  }
}
</script>

<template>
  <LayoutJugador>
    <h1>Canjear fichas regulares</h1>
    <p>Canje mínimo de 100 fichas. Cada ficha regular equivale a USD 0,10 simulados.</p>
    <p>Disponibles para canje: {{ formatearFichas(saldo) }} fichas regulares.</p>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <section v-if="comprobante" aria-labelledby="titulo-comprobante" role="status">
      <h2 id="titulo-comprobante">Comprobante de canje</h2>
      <p>{{ formatearFichas(comprobante.cantidad_fichas) }} fichas canjeadas.</p>
      <p>Valor simulado: {{ formatearUsd(comprobante.valor_simulado) }}</p>
      <p>Saldo regular restante: {{ formatearFichas(comprobante.saldo_regular) }} fichas</p>
      <p class="referencia">Referencia {{ comprobante.id_transaccion }}</p>
      <BotonBase @click="comprobante = null">Nuevo canje</BotonBase>
    </section>
    <form v-else class="canje" @submit.prevent="confirmar">
      <label for="cantidad-canje">Fichas para canjear</label>
      <input
        id="cantidad-canje"
        v-model.number="cantidad"
        type="number"
        min="100"
        :max="saldo"
        required
      />
      <BotonBase type="submit" :disabled="ocupado || saldo < 100">Confirmar canje</BotonBase>
    </form>
  </LayoutJugador>
</template>

<style scoped>
.canje {
  display: grid;
  gap: 0.75rem;
  max-width: 22rem;
}
.canje input {
  padding: 0.5rem;
}
.referencia {
  overflow-wrap: anywhere;
}
</style>
