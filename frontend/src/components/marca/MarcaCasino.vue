<script setup lang="ts">
import FichaCasino from './FichaCasino.vue'

const { compacta = false } = defineProps<{ compacta?: boolean }>()
</script>

<template>
  <span class="marca" :class="{ 'marca--compacta': compacta }">
    <FichaCasino :tamano="compacta ? 30 : 36" />
    <span class="marca__texto">
      <span class="marca__nombre">Casino</span>
      <span class="marca__apellido">Virtual</span>
    </span>
  </span>
</template>

<style scoped>
.marca {
  display: inline-flex;
  align-items: center;
  gap: var(--espacio-3);
  color: var(--color-oro-claro);
}
.marca__texto {
  display: flex;
  flex-direction: column;
  line-height: 1;
}
.marca__nombre {
  font-family: var(--fuente-display);
  font-weight: 700;
  font-size: 1.25rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.marca__apellido {
  margin-top: 0.3em;
  font-family: var(--fuente-display);
  font-size: 0.62rem;
  letter-spacing: 0.42em;
  text-transform: uppercase;
  color: var(--color-salvia);
}
.marca--compacta .marca__nombre {
  font-size: 1.05rem;
}
</style>
