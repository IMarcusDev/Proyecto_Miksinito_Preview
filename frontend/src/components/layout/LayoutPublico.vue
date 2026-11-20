<script setup lang="ts">
/** Estructura de las pantallas sin sesión: marca, contenido y avisos legales permanentes. */
import { ShieldCheck } from 'lucide-vue-next'

import MarcaCasino from '@/components/marca/MarcaCasino.vue'
</script>

<template>
  <div class="layout">
    <a class="layout__saltar" href="#contenido">Saltar al contenido</a>
    <header class="layout__cabecera">
      <RouterLink to="/" class="layout__marca" aria-label="Casino Virtual, ir al inicio">
        <MarcaCasino />
      </RouterLink>
      <div v-if="$slots.cabecera" class="layout__acciones"><slot name="cabecera" /></div>
    </header>

    <main id="contenido" class="layout__contenido" tabindex="-1">
      <slot />
    </main>

    <footer class="layout__pie">
      <p class="layout__mayoria">
        <ShieldCheck :size="16" aria-hidden="true" />
        Plataforma exclusiva para mayores de 18 años.
      </p>
      <p>
        Las fichas son ficticias y se compran y canjean con dinero simulado: no hay pagos reales ni
        premios en dinero.
      </p>
    </footer>
  </div>
</template>

<style scoped>
.layout {
  --margen: var(--espacio-5);
  display: grid;
  grid-template-rows: auto 1fr auto;
  min-height: 100dvh;
}

.layout__saltar {
  position: absolute;
  top: var(--espacio-2);
  left: var(--espacio-2);
  z-index: 10;
  padding: var(--espacio-2) var(--espacio-4);
  border-radius: var(--radio-sm);
  background: var(--color-oro);
  color: var(--color-oro-tinta);
  font-weight: 600;
  transform: translateY(-200%);
}
.layout__saltar:focus {
  transform: none;
}

.layout__cabecera {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--espacio-4);
  width: 100%;
  max-width: var(--ancho-contenido);
  margin: 0 auto;
  padding: var(--espacio-5) var(--margen) var(--espacio-4);
}
.layout__marca {
  text-decoration: none;
}

.layout__contenido {
  width: 100%;
  max-width: var(--ancho-contenido);
  margin: 0 auto;
  padding: var(--espacio-6) var(--margen) var(--espacio-12);
  outline: none;
}

.layout__pie {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: var(--espacio-2) var(--espacio-8);
  width: 100%;
  max-width: var(--ancho-contenido);
  margin: 0 auto;
  padding: var(--espacio-6) var(--margen) var(--espacio-8);
  /* Filete alineado con el contenido, no con el borde del pie. */
  background: linear-gradient(var(--color-borde), var(--color-borde)) top center /
    calc(100% - 2 * var(--margen)) 1px no-repeat;
  color: var(--color-salvia-tenue);
  font-size: var(--texto-xs);
}
.layout__pie p:last-child {
  max-width: 34rem;
}
.layout__mayoria {
  display: inline-flex;
  align-items: center;
  gap: var(--espacio-2);
  color: var(--color-salvia);
}

@media (min-width: 48rem) {
  .layout {
    --margen: var(--espacio-8);
  }
}
</style>
