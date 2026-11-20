<script setup lang="ts">
/**
 * Ficha de casino del logotipo. El color del canto comunica estado cuando se usa como
 * indicador (oro = normal, verde = sano, ámbar = degradado, rojo = caído).
 */
export type TonoFicha = 'oro' | 'exito' | 'advertencia' | 'peligro'

const {
  tono = 'oro',
  tamano = 40,
  girando = false,
} = defineProps<{
  tono?: TonoFicha
  tamano?: number
  girando?: boolean
}>()

const MUESCAS = [0, 45, 90, 135, 180, 225, 270, 315]
</script>

<template>
  <svg
    class="ficha"
    :class="[`ficha--${tono}`, { 'ficha--girando': girando }]"
    :width="tamano"
    :height="tamano"
    viewBox="0 0 64 64"
    aria-hidden="true"
    focusable="false"
  >
    <g class="ficha__canto">
      <circle cx="32" cy="32" r="30" class="ficha__aro" />
      <rect
        v-for="angulo in MUESCAS"
        :key="angulo"
        x="29"
        y="2"
        width="6"
        height="9"
        rx="1"
        class="ficha__muesca"
        :transform="`rotate(${angulo} 32 32)`"
      />
    </g>
    <circle cx="32" cy="32" r="17" class="ficha__centro" />
    <circle cx="32" cy="32" r="12" class="ficha__guarda" />
  </svg>
</template>

<style scoped>
.ficha {
  --tono: var(--color-oro);
  flex: none;
  display: block;
}
.ficha--exito {
  --tono: var(--color-exito);
}
.ficha--advertencia {
  --tono: var(--color-advertencia);
}
.ficha--peligro {
  --tono: var(--color-peligro);
}

.ficha__aro {
  fill: var(--tono);
  transition: fill var(--duracion-media) var(--curva);
}
.ficha__muesca {
  fill: var(--color-fieltro);
}
.ficha__centro {
  fill: var(--color-mesa);
  stroke: var(--color-fieltro);
  stroke-width: 2;
}
.ficha__guarda {
  fill: none;
  stroke: var(--tono);
  stroke-width: 1.5;
  stroke-dasharray: 3 3;
  transition: stroke var(--duracion-media) var(--curva);
}

.ficha__canto {
  transform-origin: 32px 32px;
}
.ficha--girando .ficha__canto {
  animation: girar-ficha 900ms var(--curva);
}

@keyframes girar-ficha {
  to {
    transform: rotate(360deg);
  }
}
</style>
