<script setup lang="ts">
/**
 * Código numérico en casillas (activación y segundo factor). Admite pegar el código completo,
 * avanza solo y retrocede con Retroceso. El valor es una cadena de dígitos.
 */
import { computed, nextTick, ref, useTemplateRef } from 'vue'

const {
  longitud = 6,
  etiqueta,
  invalido = false,
} = defineProps<{
  longitud?: number
  etiqueta: string
  invalido?: boolean
}>()
const emit = defineEmits<{ completo: [codigo: string] }>()
const codigo = defineModel<string>({ required: true })
const casillas = useTemplateRef<HTMLInputElement[]>('casillas')
const digitos = computed(() => Array.from({ length: longitud }, (_, i) => codigo.value[i] ?? ''))
const activa = ref(0)

async function enfocar(indice: number): Promise<void> {
  await nextTick()
  casillas.value?.[Math.max(0, Math.min(indice, longitud - 1))]?.focus()
}

/** Devuelve el valor limpio: el modelo del padre solo se refleja en el siguiente render. */
function fijar(valor: string): string {
  const limpio = valor.replace(/\D/g, '').slice(0, longitud)
  codigo.value = limpio
  if (limpio.length === longitud) emit('completo', limpio)
  return limpio
}

function alEscribir(indice: number, evento: Event): void {
  const entrada = evento.target as HTMLInputElement
  const nuevos = entrada.value.replace(/\D/g, '')
  if (!nuevos) {
    entrada.value = digitos.value[indice] ?? ''
    return
  }
  const base = codigo.value.padEnd(indice, ' ').slice(0, indice)
  fijar((base + nuevos + codigo.value.slice(indice + nuevos.length)).replace(/\s/g, ''))
  void enfocar(indice + nuevos.length)
}

function alTeclear(indice: number, evento: KeyboardEvent): void {
  if (evento.key === 'Backspace' && !digitos.value[indice] && indice > 0) {
    fijar(codigo.value.slice(0, indice - 1))
    void enfocar(indice - 1)
  } else if (evento.key === 'Backspace') {
    fijar(codigo.value.slice(0, indice) + codigo.value.slice(indice + 1))
  } else if (evento.key === 'ArrowLeft') {
    void enfocar(indice - 1)
  } else if (evento.key === 'ArrowRight') {
    void enfocar(indice + 1)
  }
}

function alPegar(evento: ClipboardEvent): void {
  evento.preventDefault()
  void enfocar(fijar(evento.clipboardData?.getData('text') ?? '').length)
}
</script>

<template>
  <fieldset class="codigo" :class="{ 'codigo--invalido': invalido }">
    <legend class="codigo__etiqueta">{{ etiqueta }}</legend>
    <div class="codigo__casillas">
      <input
        v-for="(digito, indice) in digitos"
        :key="indice"
        ref="casillas"
        class="codigo__casilla cifra"
        :class="{ 'codigo__casilla--activa': activa === indice }"
        :value="digito"
        inputmode="numeric"
        autocomplete="one-time-code"
        maxlength="6"
        :aria-label="`Dígito ${indice + 1} de ${longitud}`"
        :aria-invalid="invalido ? 'true' : undefined"
        @focus="activa = indice"
        @input="alEscribir(indice, $event)"
        @keydown="alTeclear(indice, $event)"
        @paste="alPegar"
      />
    </div>
  </fieldset>
</template>

<style scoped>
.codigo {
  margin: 0;
  padding: 0;
  border: 0;
  min-width: 0;
}
.codigo__etiqueta {
  margin-bottom: var(--espacio-2);
  padding: 0;
  font-size: var(--texto-sm);
  font-weight: 500;
}
.codigo__casillas {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: var(--espacio-2);
}
.codigo__casilla {
  width: 100%;
  aspect-ratio: 1 / 1.05;
  max-height: 3.6rem;
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  background: var(--color-pano);
  color: var(--color-marfil);
  font-size: var(--texto-xl);
  font-weight: 600;
  text-align: center;
  caret-color: var(--color-oro);
}
.codigo__casilla:focus-visible {
  border-color: var(--color-oro);
  border-radius: var(--radio-md);
  box-shadow: 0 0 0 3px var(--color-oro-velo);
}
.codigo--invalido .codigo__casilla {
  border-color: var(--color-peligro);
}
</style>
