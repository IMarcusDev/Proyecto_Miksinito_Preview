<script setup lang="ts">
import { onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutGestion from '@/components/layout/LayoutGestion.vue'
import { configurarJuego, juegosConfigurables, type JuegoConfigurable } from '@/services/gestion'
import { erroresDe } from '@/utils/errores'

const juegos = ref<JuegoConfigurable[]>([])
const ocupado = ref(false)
const error = ref<string | null>(null)
const mensaje = ref('')

async function ejecutar(juego?: JuegoConfigurable): Promise<void> {
  ocupado.value = true
  error.value = ''
  mensaje.value = ''
  try {
    if (juego) await configurarJuego(juego)
    juegos.value = await juegosConfigurables()
    if (juego) mensaje.value = `Configuración publicada para ${juego.nombre_juego}.`
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupado.value = false
  }
}

onMounted(() => void ejecutar())
</script>

<template>
  <LayoutGestion>
    <h1>Configuración de juegos</h1>
    <p>Los cambios se aplican a las partidas nuevas.</p>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <p v-if="mensaje" role="status">{{ mensaje }}</p>
    <p v-if="ocupado && !juegos.length" role="status">Cargando juegos…</p>
    <details v-for="juego in juegos" :key="juego.id_juego" class="juego">
      <summary>{{ juego.nombre_juego }} · Versión {{ juego.version }}</summary>
      <form class="campos" @submit.prevent="ejecutar(juego)">
        <label><input v-model="juego.habilitado" type="checkbox" /> Juego habilitado</label>
        <label
          >Apuesta mínima
          <input v-model.number="juego.apuesta_minima" type="number" min="1" max="4999" required
        /></label>
        <label
          >Apuesta máxima
          <input v-model.number="juego.apuesta_maxima" type="number" min="2" max="5000" required
        /></label>
        <fieldset v-if="juego.pagos.length" class="campos">
          <legend>Multiplicadores de pago</legend>
          <label v-for="pago in juego.pagos" :key="pago.combinacion">
            {{ pago.descripcion || pago.combinacion }}
            <input
              v-model.number="pago.multiplicador"
              type="number"
              min="0.01"
              max="50"
              step="0.01"
              required
            />
          </label>
        </fieldset>
        <BotonBase type="submit" :disabled="ocupado">Publicar nueva versión</BotonBase>
      </form>
    </details>
  </LayoutGestion>
</template>

<style scoped>
.juego {
  padding: 1rem;
  margin-block: 1rem;
  border: 1px solid var(--color-salvia);
}
.juego summary {
  cursor: pointer;
}
.campos {
  display: grid;
  justify-items: start;
  gap: 0.75rem;
  margin-top: 1rem;
  min-inline-size: 0;
}
input[type='number'] {
  max-width: 6rem;
}
</style>
