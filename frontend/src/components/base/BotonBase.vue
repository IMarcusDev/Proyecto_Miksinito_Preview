<script setup lang="ts">
/**
 * Botón del sistema de diseño. Con `to` se renderiza como enlace de Vue Router.
 * Mientras `cargando` es verdadero, queda deshabilitado y anuncia el estado a lectores.
 */
import { computed } from 'vue'
import type { RouteLocationRaw } from 'vue-router'

export type VarianteBoton = 'primario' | 'secundario' | 'fantasma'
export type TamanoBoton = 'sm' | 'md' | 'lg'

const {
  variante = 'primario',
  tamano = 'md',
  tipo = 'button',
  cargando = false,
  deshabilitado = false,
  bloque = false,
  to,
} = defineProps<{
  variante?: VarianteBoton
  tamano?: TamanoBoton
  tipo?: 'button' | 'submit' | 'reset'
  cargando?: boolean
  deshabilitado?: boolean
  bloque?: boolean
  to?: RouteLocationRaw
}>()

const emit = defineEmits<{ click: [evento: MouseEvent] }>()

const clases = computed(() => [
  'boton',
  `boton--${variante}`,
  `boton--${tamano}`,
  { 'boton--bloque': bloque, 'boton--cargando': cargando },
])
const inactivo = computed(() => deshabilitado || cargando)

function alPulsar(evento: MouseEvent): void {
  if (!inactivo.value) emit('click', evento)
}
</script>

<template>
  <RouterLink v-if="to" :to="to" :class="clases">
    <slot name="icono" />
    <slot />
  </RouterLink>
  <button
    v-else
    :type="tipo"
    :class="clases"
    :disabled="inactivo"
    :aria-busy="cargando || undefined"
    @click="alPulsar"
  >
    <span v-if="cargando" class="boton__giro" aria-hidden="true" />
    <slot v-else name="icono" />
    <slot />
  </button>
</template>

<style scoped>
.boton {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--espacio-2);
  border: 1px solid transparent;
  border-radius: var(--radio-md);
  font-weight: 600;
  line-height: 1;
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  transition:
    background-color var(--duracion-rapida) var(--curva),
    border-color var(--duracion-rapida) var(--curva),
    color var(--duracion-rapida) var(--curva),
    transform var(--duracion-rapida) var(--curva);
}
.boton:active:not(:disabled) {
  transform: translateY(1px);
}
.boton:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}
.boton:focus-visible {
  border-radius: var(--radio-md);
}

.boton--sm {
  min-height: 2.25rem;
  padding: 0 var(--espacio-3);
  font-size: var(--texto-sm);
}
.boton--md {
  min-height: 2.75rem;
  padding: 0 var(--espacio-5);
  font-size: var(--texto-base);
}
.boton--lg {
  min-height: 3.25rem;
  padding: 0 var(--espacio-6);
  font-size: var(--texto-lg);
}
.boton--bloque {
  width: 100%;
}

.boton--primario {
  background: var(--color-oro);
  color: var(--color-oro-tinta);
}
.boton--primario:hover:not(:disabled) {
  background: var(--color-oro-claro);
}

.boton--secundario {
  background: transparent;
  border-color: var(--color-oro);
  color: var(--color-oro-claro);
}
.boton--secundario:hover:not(:disabled) {
  background: var(--color-oro-velo);
}

.boton--fantasma {
  background: transparent;
  color: var(--color-salvia);
}
.boton--fantasma:hover:not(:disabled) {
  background: var(--color-pano);
  color: var(--color-marfil);
}

.boton__giro {
  width: 1em;
  height: 1em;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: girar 700ms linear infinite;
}

@keyframes girar {
  to {
    transform: rotate(360deg);
  }
}
</style>
