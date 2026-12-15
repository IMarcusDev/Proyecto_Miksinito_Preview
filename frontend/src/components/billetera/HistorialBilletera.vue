<script setup lang="ts">
import { ref, watch } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import { consultarMovimientos } from '@/services/billetera'
import type { Movimiento, PaginaMovimientos } from '@/types/usuarios'
import { erroresDe } from '@/utils/errores'
import { formatearFichas, LOCALE, ZONA_HORARIA } from '@/utils/formato'

const props = defineProps<{ ultimaCompra: string | undefined }>()
const historial = ref<PaginaMovimientos | null>(null)
const cargando = ref(false)
const error = ref<string | null>(null)

const nombres: Record<Movimiento['tipo_transaccion'], string> = {
  compra: 'Compra',
  canje: 'Canje',
  bono: 'Bono',
  apuesta: 'Apuesta',
  premio: 'Premio',
  devolucion: 'Devolución',
}
const formatoFecha = new Intl.DateTimeFormat(LOCALE, {
  dateStyle: 'short',
  timeStyle: 'short',
  timeZone: ZONA_HORARIA,
})

let ultimaSolicitud = 0

async function cargar(pagina: number): Promise<void> {
  const solicitud = ++ultimaSolicitud
  cargando.value = true
  error.value = null
  try {
    const respuesta = await consultarMovimientos(pagina)
    if (solicitud === ultimaSolicitud) historial.value = respuesta
  } catch (fallo) {
    if (solicitud === ultimaSolicitud) error.value = erroresDe(fallo, {}).general
  } finally {
    if (solicitud === ultimaSolicitud) cargando.value = false
  }
}

watch(
  () => props.ultimaCompra,
  () => void cargar(1),
  { immediate: true },
)

function cantidad(movimiento: Movimiento): string {
  const debito = ['apuesta', 'canje'].includes(movimiento.tipo_transaccion)
  return `${debito ? '−' : '+'}${formatearFichas(movimiento.monto_fichas)}`
}
</script>

<template>
  <section aria-labelledby="titulo-movimientos" :aria-busy="cargando">
    <h2 id="titulo-movimientos">Historial de movimientos</h2>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <p v-else-if="cargando && !historial" role="status">Cargando movimientos…</p>
    <p v-else-if="historial?.total === 0">Todavía no tienes movimientos.</p>

    <template v-if="historial && historial.total > 0">
      <ul>
        <li v-for="movimiento in historial.movimientos" :key="movimiento.id_transaccion">
          <div>
            <strong>{{ nombres[movimiento.tipo_transaccion] }}</strong>
            <span>Ficha {{ movimiento.tipo_ficha }}</span>
          </div>
          <div>
            <strong class="cifra">{{ cantidad(movimiento) }}</strong>
            <span>Saldo {{ formatearFichas(movimiento.saldo_resultante) }}</span>
          </div>
          <time :datetime="movimiento.fecha_transaccion">
            {{ formatoFecha.format(new Date(movimiento.fecha_transaccion)) }}
          </time>
        </li>
      </ul>
      <nav v-if="historial.total > historial.tamano" aria-label="Páginas de movimientos">
        <BotonBase
          variante="secundario"
          :deshabilitado="cargando || historial.pagina === 1"
          @click="cargar(historial.pagina - 1)"
        >
          Anterior
        </BotonBase>
        <span aria-live="polite"
          >{{ historial.pagina }} / {{ Math.ceil(historial.total / historial.tamano) }}</span
        >
        <BotonBase
          variante="secundario"
          :deshabilitado="cargando || historial.pagina * historial.tamano >= historial.total"
          @click="cargar(historial.pagina + 1)"
        >
          Siguiente
        </BotonBase>
      </nav>
    </template>
  </section>
</template>

<style scoped>
section,
ul {
  display: grid;
  gap: var(--espacio-3);
}

h2 {
  font-size: var(--texto-lg);
  font-weight: 600;
}

ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

li {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--espacio-2);
  padding: var(--espacio-3) var(--espacio-4);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background: var(--color-mesa);
}

li div {
  display: grid;
}

li div:nth-child(2) {
  text-align: right;
}

li span,
li time {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}

nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--espacio-3);
}

@media (min-width: 36rem) {
  li {
    grid-template-columns: repeat(2, minmax(0, 1fr)) auto;
    align-items: center;
    gap: var(--espacio-5);
  }
}
</style>
