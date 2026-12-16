<script setup lang="ts">
import { computed, ref, watch } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import LayoutGestion from '@/components/layout/LayoutGestion.vue'
import { resumen, type Periodo } from '@/services/gestion'
import { erroresDe } from '@/utils/errores'
import { formatearFichas } from '@/utils/formato'

const dias = ref<Periodo>('1')
const datos = ref<Awaited<ReturnType<typeof resumen>>>()
const error = ref<string | null>(null)
const cargando = ref(false)
const maximoPartidas = computed(() =>
  Math.max(1, ...(datos.value?.partidas ?? []).map((fila) => fila.partidas)),
)

watch(
  dias,
  async (periodo, _, alInvalidar) => {
    let vigente = true
    alInvalidar(() => {
      vigente = false
    })
    datos.value = undefined
    error.value = ''
    cargando.value = true
    try {
      const resultado = await resumen(periodo)
      if (vigente) datos.value = resultado
    } catch (fallo) {
      if (vigente) error.value = erroresDe(fallo, {}).general
    } finally {
      if (vigente) cargando.value = false
    }
  },
  { immediate: true },
)
</script>

<template>
  <LayoutGestion>
    <h1>Estadísticas</h1>
    <label for="periodo">Período</label>
    <select id="periodo" v-model="dias">
      <option value="1">Hoy</option>
      <option value="7">Últimos 7 días</option>
      <option value="30">Últimos 30 días</option>
    </select>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <p v-if="cargando" role="status">Cargando estadísticas…</p>
    <p v-else-if="datos?.sin_datos" role="status">Sin datos para el período.</p>
    <template v-else-if="datos">
      <dl class="indicadores">
        <div>
          <dt>Jugadores registrados</dt>
          <dd>{{ datos.usuarios_registrados }}</dd>
        </div>
        <div>
          <dt>Fichas compradas</dt>
          <dd>{{ formatearFichas(datos.fichas_compradas) }}</dd>
        </div>
        <div>
          <dt>Fichas apostadas</dt>
          <dd>{{ formatearFichas(datos.fichas_apostadas) }}</dd>
        </div>
        <div>
          <dt>Fichas pagadas</dt>
          <dd>{{ formatearFichas(datos.fichas_pagadas) }}</dd>
        </div>
        <div>
          <dt>Retorno observado al jugador</dt>
          <dd>
            {{
              datos.retorno_porcentaje === null ? 'Sin apuestas' : `${datos.retorno_porcentaje} %`
            }}
          </dd>
        </div>
      </dl>
      <h2>Partidas por juego y día</h2>
      <ul v-if="datos.partidas.length" class="partidas">
        <li v-for="fila in datos.partidas" :key="`${fila.fecha}-${fila.juego}`">
          <time :datetime="fila.fecha">{{ fila.fecha }}</time> · {{ fila.juego }} ·
          {{ fila.partidas }} partidas
          <div class="barra" aria-hidden="true">
            <span :style="{ width: `${(100 * fila.partidas) / maximoPartidas}%` }" />
          </div>
        </li>
      </ul>
      <p v-else>Sin partidas cerradas en el período.</p>
    </template>
  </LayoutGestion>
</template>

<style scoped>
.indicadores {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr));
  gap: 1rem;
}
.indicadores dd {
  margin: 0;
  font-size: 1.5rem;
}
.partidas {
  padding-inline: 0;
  list-style: none;
  display: grid;
  gap: 0.75rem;
}
.barra {
  background: var(--color-oro-velo);
  height: 0.5rem;
  max-width: 32rem;
}
.barra span {
  display: block;
  height: 100%;
  background: var(--color-oro);
}
</style>
