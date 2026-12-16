<script setup lang="ts">
/** Consumo de un límite (juego responsable). Al 80 % se tiñe de ámbar y al 100 % de rojo. */
import { computed } from 'vue'

const { valor, maximo, etiqueta, detalle } = defineProps<{
  valor: number
  maximo: number
  etiqueta: string
  detalle: string
}>()

const porcentaje = computed(() => (maximo > 0 ? Math.min(100, (valor / maximo) * 100) : 0))
const tono = computed(() =>
  porcentaje.value >= 100 ? 'peligro' : porcentaje.value >= 80 ? 'advertencia' : 'oro',
)
</script>

<template>
  <div class="progreso" :class="`progreso--${tono}`">
    <div class="progreso__cabecera">
      <span>{{ etiqueta }}</span>
      <span class="progreso__detalle cifra">{{ detalle }}</span>
    </div>
    <div
      class="progreso__pista"
      role="progressbar"
      :aria-label="etiqueta"
      :aria-valuenow="valor"
      aria-valuemin="0"
      :aria-valuemax="maximo"
      :aria-valuetext="detalle"
    >
      <div class="progreso__relleno" :style="{ width: `${porcentaje}%` }" />
    </div>
  </div>
</template>

<style scoped>
.progreso {
  --tono: var(--color-oro);
  display: grid;
  gap: var(--espacio-2);
}
.progreso--advertencia {
  --tono: var(--color-advertencia);
}
.progreso--peligro {
  --tono: var(--color-peligro);
}
.progreso__cabecera {
  display: flex;
  justify-content: space-between;
  gap: var(--espacio-3);
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.progreso__detalle {
  color: var(--color-marfil);
  font-weight: 600;
}
.progreso__pista {
  height: 0.4rem;
  overflow: hidden;
  border-radius: var(--radio-pildora);
  background: var(--color-pano);
}
.progreso__relleno {
  height: 100%;
  border-radius: inherit;
  background: var(--tono);
  transition: width var(--duracion-media) var(--curva);
}
</style>
