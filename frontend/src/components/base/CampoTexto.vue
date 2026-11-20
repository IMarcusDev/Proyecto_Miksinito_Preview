<script setup lang="ts">
/** Campo de formulario con etiqueta, ayuda y error asociados por ARIA. */
import { Eye, EyeOff } from 'lucide-vue-next'
import { computed, ref, useId } from 'vue'

const {
  etiqueta,
  tipo = 'text',
  error,
  ayuda,
  autocompletar,
  modoEntrada,
  longitudMaxima,
  requerido = false,
} = defineProps<{
  etiqueta: string
  tipo?: 'text' | 'email' | 'password' | 'date'
  error?: string
  ayuda?: string
  autocompletar?: string
  modoEntrada?: 'text' | 'numeric' | 'email'
  longitudMaxima?: number
  requerido?: boolean
}>()

const modelo = defineModel<string>({ required: true })

const id = useId()
const visible = ref(false)
const tipoEfectivo = computed(() => (tipo === 'password' && visible.value ? 'text' : tipo))
const descripcion = computed(
  () =>
    [error ? `${id}-error` : null, ayuda ? `${id}-ayuda` : null].filter(Boolean).join(' ') ||
    undefined,
)
</script>

<template>
  <div class="campo" :class="{ 'campo--error': error }">
    <label class="campo__etiqueta" :for="id">{{ etiqueta }}</label>
    <div class="campo__control">
      <input
        :id="id"
        v-model="modelo"
        class="campo__entrada"
        :type="tipoEfectivo"
        :autocomplete="autocompletar"
        :inputmode="modoEntrada"
        :maxlength="longitudMaxima"
        :required="requerido"
        :aria-invalid="error ? 'true' : undefined"
        :aria-describedby="descripcion"
      />
      <button
        v-if="tipo === 'password'"
        type="button"
        class="campo__ojo"
        :aria-label="visible ? 'Ocultar contraseña' : 'Mostrar contraseña'"
        :aria-pressed="visible"
        @click="visible = !visible"
      >
        <EyeOff v-if="visible" :size="18" aria-hidden="true" />
        <Eye v-else :size="18" aria-hidden="true" />
      </button>
    </div>
    <p v-if="error" :id="`${id}-error`" class="campo__error" role="alert">{{ error }}</p>
    <p v-else-if="ayuda" :id="`${id}-ayuda`" class="campo__ayuda">{{ ayuda }}</p>
  </div>
</template>

<style scoped>
.campo {
  display: grid;
  gap: var(--espacio-2);
  min-width: 0;
}
.campo__etiqueta {
  color: var(--color-marfil);
  font-size: var(--texto-sm);
  font-weight: 500;
}
.campo__control {
  position: relative;
}
.campo__entrada {
  width: 100%;
  min-height: 2.9rem;
  padding: 0 var(--espacio-4);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  background: var(--color-pano);
  color: var(--color-marfil);
  font-size: var(--texto-base);
  transition:
    border-color var(--duracion-rapida) var(--curva),
    box-shadow var(--duracion-rapida) var(--curva);
}
.campo__entrada::placeholder {
  color: var(--color-salvia-tenue);
}
.campo__entrada:hover {
  border-color: var(--color-borde-fuerte);
}
.campo__entrada:focus-visible {
  border-color: var(--color-oro);
  border-radius: var(--radio-md);
  box-shadow: 0 0 0 3px var(--color-oro-velo);
}
.campo__entrada[type='date'] {
  color-scheme: dark;
}
.campo__control:has(.campo__ojo) .campo__entrada {
  padding-right: 3rem;
}
.campo__ojo {
  position: absolute;
  inset: 0 0 0 auto;
  display: grid;
  place-items: center;
  width: 2.9rem;
  border: 0;
  background: none;
  color: var(--color-salvia);
  cursor: pointer;
}
.campo__ojo:hover {
  color: var(--color-marfil);
}
.campo--error .campo__entrada {
  border-color: var(--color-peligro);
}
.campo__error {
  color: var(--color-peligro);
  font-size: var(--texto-sm);
}
.campo__ayuda {
  color: var(--color-salvia-tenue);
  font-size: var(--texto-xs);
}
</style>
