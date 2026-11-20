<script setup lang="ts">
import { computed } from 'vue'

import InsigniaEstado, { type TonoInsignia } from '@/components/base/InsigniaEstado.vue'
import type { DescripcionServicio } from '@/constants/servicios'
import type { EstadoServicio, SaludServicio } from '@/types/api'
import { formatearLatencia } from '@/utils/formato'

const { servicio, salud } = defineProps<{
  servicio: DescripcionServicio
  salud: SaludServicio | undefined
}>()

const PRESENTACION: Record<EstadoServicio | 'desconocido', { texto: string; tono: TonoInsignia }> =
  {
    ok: { texto: 'Operativo', tono: 'exito' },
    degradado: { texto: 'Degradado', tono: 'advertencia' },
    caido: { texto: 'Sin respuesta', tono: 'peligro' },
    desconocido: { texto: 'Sin datos', tono: 'neutro' },
  }

const estado = computed(() => PRESENTACION[salud?.estado ?? 'desconocido'])
const baseDatos = computed(() => salud?.dependencias.bd)
</script>

<template>
  <li class="fila" :data-servicio="servicio.id">
    <component :is="servicio.icono" class="fila__icono" :size="20" aria-hidden="true" />
    <div class="fila__identidad">
      <p class="fila__nombre">{{ servicio.nombre }}</p>
      <p class="fila__funcion">{{ servicio.funcion }}</p>
    </div>
    <dl class="fila__datos">
      <div v-if="baseDatos" class="fila__dato">
        <dt>Base de datos</dt>
        <dd :class="{ 'fila__dd--error': baseDatos !== 'ok' }">
          {{ baseDatos === 'ok' ? 'Conectada' : 'Sin conexión' }}
        </dd>
      </div>
      <div class="fila__dato">
        <dt>Versión</dt>
        <dd class="cifra">{{ salud?.version ?? 'n/d' }}</dd>
      </div>
      <div class="fila__dato">
        <dt>Respuesta</dt>
        <dd class="cifra">{{ formatearLatencia(salud?.latencia_ms ?? null) }}</dd>
      </div>
    </dl>
    <InsigniaEstado class="fila__estado" :tono="estado.tono">{{ estado.texto }}</InsigniaEstado>
  </li>
</template>

<style scoped>
.fila {
  display: grid;
  grid-template-columns: auto 1fr;
  grid-template-areas:
    'icono identidad'
    'icono estado'
    'icono datos';
  gap: var(--espacio-2) var(--espacio-4);
  align-items: center;
  padding: var(--espacio-4) var(--espacio-5);
}
.fila + .fila {
  border-top: 1px solid var(--color-borde);
}

.fila__icono {
  grid-area: icono;
  align-self: start;
  margin-top: 0.15rem;
  color: var(--color-oro);
}
.fila__identidad {
  grid-area: identidad;
  min-width: 0;
}
.fila__nombre {
  font-weight: 600;
}
.fila__funcion {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.fila__estado {
  grid-area: estado;
  justify-self: start;
}

.fila__datos {
  grid-area: datos;
  display: flex;
  flex-wrap: wrap;
  gap: var(--espacio-1) var(--espacio-6);
  margin: 0;
  font-size: var(--texto-sm);
}
.fila__dato {
  display: flex;
  gap: var(--espacio-2);
}
.fila__dato dt {
  color: var(--color-salvia-tenue);
}
.fila__dato dd {
  margin: 0;
  color: var(--color-marfil);
}
.fila__dd--error {
  color: var(--color-peligro) !important;
}

@media (min-width: 60rem) {
  .fila {
    grid-template-columns: auto minmax(14rem, 1fr) auto 8.5rem;
    grid-template-areas: 'icono identidad datos estado';
  }
  .fila__estado {
    justify-self: end;
  }
  .fila__datos {
    display: grid;
    grid-template-columns: 9rem 4.5rem 6.5rem;
    column-gap: var(--espacio-6);
  }
  .fila__dato {
    flex-direction: column;
    gap: 0;
  }
  .fila__dato:only-of-type,
  .fila__dato:first-child:nth-last-child(2) {
    grid-column-start: 2;
  }
  .fila__dato dt {
    font-size: var(--texto-xs);
  }
}
</style>
