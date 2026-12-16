<script setup lang="ts">
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import { RUTAS } from '@/router/nombres'
import { useBilleteraStore } from '@/stores/billetera'
import { formatearFichas } from '@/utils/formato'

const billetera = useBilleteraStore()
</script>

<template>
  <LayoutJugador>
    <h1>Límite diario alcanzado</h1>
    <p>Tu límite se reinicia a las 00:00 (hora de Ecuador).</p>
    <dl v-if="billetera.saldo">
      <dt>Fichas regulares</dt>
      <dd>{{ formatearFichas(billetera.saldo.saldo_regular) }}</dd>
      <dt>Fichas promocionales</dt>
      <dd>{{ formatearFichas(billetera.saldo.saldo_promocional) }}</dd>
    </dl>
    <BotonBase :to="{ name: RUTAS.canje }">Canjear fichas regulares</BotonBase>
  </LayoutJugador>
</template>
