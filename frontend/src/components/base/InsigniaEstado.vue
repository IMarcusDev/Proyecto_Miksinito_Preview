<script setup lang="ts">
/** Insignia de estado: el color nunca es la única señal, siempre va acompañado de texto. */
export type TonoInsignia = 'exito' | 'advertencia' | 'peligro' | 'neutro'

const { tono = 'neutro', punto = true } = defineProps<{ tono?: TonoInsignia; punto?: boolean }>()
</script>

<template>
  <span class="insignia" :class="`insignia--${tono}`">
    <span v-if="punto" class="insignia__punto" aria-hidden="true" />
    <slot />
  </span>
</template>

<style scoped>
.insignia {
  --tono: var(--color-salvia);
  --velo: var(--color-pano);
  display: inline-flex;
  align-items: center;
  gap: var(--espacio-2);
  padding: 0.3rem 0.65rem;
  border-radius: var(--radio-pildora);
  background: var(--velo);
  color: var(--tono);
  font-size: var(--texto-xs);
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
}
.insignia--exito {
  --tono: var(--color-exito);
  --velo: var(--color-exito-velo);
}
.insignia--advertencia {
  --tono: var(--color-advertencia);
  --velo: var(--color-advertencia-velo);
}
.insignia--peligro {
  --tono: var(--color-peligro);
  --velo: var(--color-peligro-velo);
}
.insignia__punto {
  width: 0.45rem;
  height: 0.45rem;
  border-radius: 50%;
  background: currentColor;
}
</style>
