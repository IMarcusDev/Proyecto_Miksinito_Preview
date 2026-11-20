<script setup lang="ts">
/** Aviso en línea. Los de tono "peligro" se anuncian de inmediato a lectores de pantalla. */
import { CircleAlert, Info, TriangleAlert } from 'lucide-vue-next'
import { computed } from 'vue'

export type TonoAviso = 'informacion' | 'advertencia' | 'peligro'

const { tono = 'informacion', titulo } = defineProps<{ tono?: TonoAviso; titulo?: string }>()

const icono = computed(
  () => ({ informacion: Info, advertencia: TriangleAlert, peligro: CircleAlert })[tono],
)
</script>

<template>
  <div class="aviso" :class="`aviso--${tono}`" :role="tono === 'peligro' ? 'alert' : 'status'">
    <component :is="icono" class="aviso__icono" :size="20" aria-hidden="true" />
    <div class="aviso__cuerpo">
      <p v-if="titulo" class="aviso__titulo">{{ titulo }}</p>
      <div class="aviso__texto"><slot /></div>
    </div>
    <div v-if="$slots.acciones" class="aviso__acciones"><slot name="acciones" /></div>
  </div>
</template>

<style scoped>
.aviso {
  --tono: var(--color-oro);
  --velo: var(--color-oro-velo);
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: var(--espacio-3);
  padding: var(--espacio-4) var(--espacio-5);
  border: 1px solid color-mix(in srgb, var(--tono) 45%, transparent);
  border-radius: var(--radio-md);
  background: var(--velo);
}
.aviso--advertencia {
  --tono: var(--color-advertencia);
  --velo: var(--color-advertencia-velo);
}
.aviso--peligro {
  --tono: var(--color-peligro);
  --velo: var(--color-peligro-velo);
}
.aviso__icono {
  flex: none;
  margin-top: 0.1rem;
  color: var(--tono);
}
.aviso__cuerpo {
  flex: 1 1 16rem;
  min-width: 0;
}
.aviso__titulo {
  font-weight: 600;
}
.aviso__texto {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.aviso__acciones {
  display: flex;
  gap: var(--espacio-2);
  align-self: center;
}
</style>
