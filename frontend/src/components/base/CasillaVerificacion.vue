<script setup lang="ts">
import { Check } from 'lucide-vue-next'
import { useId } from 'vue'

const { error } = defineProps<{ error?: string }>()
const marcada = defineModel<boolean>({ required: true })
const id = useId()
</script>

<template>
  <div class="casilla" :class="{ 'casilla--error': error }">
    <label class="casilla__fila" :for="id">
      <input
        :id="id"
        v-model="marcada"
        class="casilla__entrada"
        type="checkbox"
        :aria-invalid="error ? 'true' : undefined"
        :aria-describedby="error ? `${id}-error` : undefined"
      />
      <span class="casilla__caja" aria-hidden="true"><Check :size="14" :stroke-width="3" /></span>
      <span class="casilla__texto"><slot /></span>
    </label>
    <p v-if="error" :id="`${id}-error`" class="casilla__error" role="alert">{{ error }}</p>
  </div>
</template>

<style scoped>
.casilla__fila {
  display: flex;
  align-items: flex-start;
  gap: var(--espacio-3);
  cursor: pointer;
}
.casilla__entrada {
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
}
.casilla__caja {
  flex: none;
  display: grid;
  place-items: center;
  width: 1.25rem;
  height: 1.25rem;
  margin-top: 0.1rem;
  border: 1px solid var(--color-borde-fuerte);
  border-radius: 5px;
  background: var(--color-pano);
  color: transparent;
  transition:
    background-color var(--duracion-rapida) var(--curva),
    border-color var(--duracion-rapida) var(--curva);
}
.casilla__entrada:checked + .casilla__caja {
  border-color: var(--color-oro);
  background: var(--color-oro);
  color: var(--color-oro-tinta);
}
.casilla__entrada:focus-visible + .casilla__caja {
  box-shadow: var(--anillo-foco);
}
.casilla--error .casilla__caja {
  border-color: var(--color-peligro);
}
.casilla__texto {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
  line-height: 1.45;
}
.casilla__error {
  margin: var(--espacio-1) 0 0 2rem;
  color: var(--color-peligro);
  font-size: var(--texto-sm);
}
</style>
