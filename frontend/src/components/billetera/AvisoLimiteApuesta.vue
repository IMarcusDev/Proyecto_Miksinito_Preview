<script setup lang="ts">
import { computed } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import { RUTAS } from '@/router/nombres'
import type { ResultadoApuesta } from '@/services/juegos'

const { saldo, rechazado = false } = defineProps<{
  saldo?: ResultadoApuesta['saldo']
  rechazado?: boolean
}>()
const agotado = computed(() => Boolean(saldo && saldo.apostado_hoy >= saldo.limite_apuestas))
const alerta = computed(() =>
  Boolean(saldo && saldo.apostado_hoy * 100 >= saldo.limite_apuestas * 80),
)
</script>

<template>
  <AvisoBanner v-if="agotado || alerta || rechazado" tono="advertencia">
    <template v-if="agotado">
      Alcanzaste el límite diario de apuestas. Podrás volver a jugar a las 00:00 de Ecuador.
      <RouterLink :to="{ name: RUTAS.limiteAlcanzado }">Ver saldo y canje</RouterLink>
    </template>
    <template v-else-if="rechazado">
      <RouterLink :to="{ name: RUTAS.juegoResponsable }"
        >Consultar consumo y límite vigente</RouterLink
      >
    </template>
    <template v-else>Ya consumiste al menos el 80 % de tu límite diario de apuestas.</template>
  </AvisoBanner>
</template>
