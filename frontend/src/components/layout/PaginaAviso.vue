<script setup lang="ts">
/** Página de error o aviso a pantalla completa (403, 404). Siempre ofrece una salida. */
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutPublico from '@/components/layout/LayoutPublico.vue'

defineProps<{ codigo: string; titulo: string }>()
</script>

<template>
  <LayoutPublico>
    <section class="aviso" aria-labelledby="titulo-aviso">
      <p class="aviso__codigo cifra" aria-hidden="true">{{ codigo }}</p>
      <h1 id="titulo-aviso" class="aviso__titulo">{{ titulo }}</h1>
      <div class="aviso__texto"><slot /></div>
      <BotonBase class="aviso__accion" to="/">Volver al inicio</BotonBase>
    </section>
  </LayoutPublico>
</template>

<style scoped>
.aviso {
  display: grid;
  justify-items: start;
  max-width: 36rem;
  padding-block: var(--espacio-12) var(--espacio-8);
}
.aviso__codigo {
  font-family: var(--fuente-display);
  font-size: clamp(4.5rem, 3rem + 8vw, 8rem);
  font-weight: 700;
  line-height: 0.9;
  color: transparent;
  -webkit-text-stroke: 1.5px var(--color-oro);
}
.aviso__titulo {
  margin-top: var(--espacio-4);
  font-family: var(--fuente-display);
  font-size: var(--texto-2xl);
  font-weight: 700;
}
.aviso__texto {
  margin-top: var(--espacio-3);
  color: var(--color-salvia);
  font-size: var(--texto-lg);
}
.aviso__accion {
  margin-top: var(--espacio-8);
}
</style>
