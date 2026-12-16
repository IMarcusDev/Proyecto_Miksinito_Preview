<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import { ErrorApi } from '@/services/http'
import AvisoLimiteApuesta from '@/components/billetera/AvisoLimiteApuesta.vue'
import * as api from '@/services/juegos'
import { useBilleteraStore } from '@/stores/billetera'
import { erroresDe } from '@/utils/errores'
import { formatearFichas } from '@/utils/formato'

const rojos = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36])
const numeros = Array.from({ length: 37 }, (_, indice) => indice)
const externas = [
  ['docena', '1', '1.ª docena'],
  ['docena', '2', '2.ª docena'],
  ['docena', '3', '3.ª docena'],
  ['columna', '1', '1.ª columna'],
  ['columna', '2', '2.ª columna'],
  ['columna', '3', '3.ª columna'],
  ['rojo_negro', 'rojo', 'Rojo'],
  ['rojo_negro', 'negro', 'Negro'],
  ['par_impar', 'par', 'Par'],
  ['par_impar', 'impar', 'Impar'],
  ['mitad', '1-18', '1–18'],
  ['mitad', '19-36', '19–36'],
] as const
const billetera = useBilleteraStore()
const juego = ref<api.Juego>()
const sesion = ref<api.SesionJuego>()
const monto = ref(25)
const apuestas = ref<api.LineaApuesta[]>([])
const total = computed(() => apuestas.value.reduce((suma, a) => suma + a.monto, 0))
const enviando = ref(false)
const pendiente = ref<api.SolicitudApuesta>()
const resultado = ref<api.ResultadoApuesta>()
const error = ref<string | null>(null)
const limiteRechazado = ref(false)

onMounted(async () => {
  try {
    juego.value = (await api.consultarCatalogo()).find(
      (item) => item.nombre_juego === 'Ruleta europea' && item.habilitado,
    )
    if (!juego.value) error.value = 'La ruleta no está disponible.'
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  }
})

function agregar(tipo: string, seleccion: string): void {
  if (!juego.value || !Number.isInteger(monto.value) || monto.value < 1) {
    error.value = 'Indica una cantidad entera de fichas por apuesta.'
    return
  }
  if (total.value + monto.value > juego.value.apuesta_maxima) {
    error.value = `El máximo por partida es de ${formatearFichas(juego.value.apuesta_maxima)} fichas.`
    return
  }
  error.value = null
  const anterior = apuestas.value.find((a) => a.tipo === tipo && a.seleccion === seleccion)
  if (anterior) anterior.monto += monto.value
  else apuestas.value.push({ tipo, seleccion, monto: monto.value })
}

function nombre(a: api.LineaApuesta): string {
  return (
    externas.find(([tipo, seleccion]) => a.tipo === tipo && a.seleccion === seleccion)?.[2] ??
    `Pleno ${a.seleccion}`
  )
}

async function girar(): Promise<void> {
  if (!juego.value || enviando.value) return
  enviando.value = true
  error.value = null
  try {
    if (!pendiente.value) {
      sesion.value ??= await api.iniciarSesionJuego()
      pendiente.value = {
        id_partida: crypto.randomUUID(),
        id_sesion: sesion.value.id_sesion,
        id_juego: juego.value.id_juego,
        monto: total.value,
        apuestas: apuestas.value.map((a) => ({ ...a })),
      }
    }
    resultado.value = await api.apostar(pendiente.value)
    pendiente.value = undefined
    apuestas.value = []
    await billetera.cargar().catch(() => undefined)
  } catch (fallo) {
    if (
      fallo instanceof ErrorApi &&
      fallo.estadoHttp &&
      fallo.estadoHttp < 500 &&
      fallo.estadoHttp !== 429
    ) {
      pendiente.value = undefined
      if (fallo.codigo === 'SESION_CERRADA') sesion.value = undefined
    }
    limiteRechazado.value = fallo instanceof ErrorApi && fallo.codigo === 'LIMITE_APUESTAS'
    error.value = erroresDe(fallo, {}).general
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <LayoutJugador>
    <h1>Ruleta europea</h1>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <AvisoLimiteApuesta :saldo="resultado?.saldo" :rechazado="Boolean(error && limiteRechazado)" />
    <div v-if="juego" class="mesa">
      <section>
        <label for="valor-ficha">Fichas por selección</label>
        <input
          id="valor-ficha"
          v-model.number="monto"
          type="number"
          min="1"
          :max="juego.apuesta_maxima"
          :disabled="enviando || !!pendiente"
        />
        <div class="numeros" aria-label="Números de la ruleta">
          <button
            v-for="numero in numeros"
            :key="numero"
            type="button"
            :class="numero === 0 ? 'verde' : rojos.has(numero) ? 'rojo' : 'negro'"
            :aria-label="`Pleno ${numero}`"
            :disabled="enviando || !!pendiente"
            @click="agregar('pleno', String(numero))"
          >
            {{ numero }}
          </button>
        </div>
        <div class="externas">
          <button
            v-for="[tipo, valor, etiqueta] in externas"
            :key="`${tipo}-${valor}`"
            type="button"
            :disabled="enviando || !!pendiente"
            @click="agregar(tipo, valor)"
          >
            {{ etiqueta }}
          </button>
        </div>
      </section>
      <aside>
        <h2>Apuestas</h2>
        <p>Total {{ formatearFichas(total) }} fichas</p>
        <p>
          Mínimo {{ juego.apuesta_minima }} · Máximo {{ formatearFichas(juego.apuesta_maxima) }}
        </p>
        <ul>
          <li v-for="(a, i) in apuestas" :key="`${a.tipo}-${a.seleccion}`">
            <span>{{ nombre(a) }} · {{ a.monto }}</span>
            <button
              type="button"
              :disabled="enviando || !!pendiente"
              :aria-label="`Quitar ${nombre(a)}`"
              @click="apuestas.splice(i, 1)"
            >
              Quitar
            </button>
          </li>
        </ul>
        <BotonBase
          :cargando="enviando"
          :deshabilitado="!pendiente && total < juego.apuesta_minima"
          @click="girar"
        >
          {{ pendiente ? 'Reintentar tirada' : 'Girar ruleta' }}
        </BotonBase>
        <div v-if="resultado" aria-live="polite">
          <h2>
            {{
              resultado.estado_partida === 'anulada'
                ? 'Partida anulada. Apuesta devuelta.'
                : `Salió ${resultado.resultado?.join(' ')}`
            }}
          </h2>
          <p v-if="resultado.estado_partida === 'cerrada'">
            Premio {{ formatearFichas(resultado.premio) }} fichas
          </p>
          <p v-if="resultado.saldo">
            Saldo actualizado
            {{ formatearFichas(resultado.saldo.saldo_regular + resultado.saldo.saldo_promocional) }}
          </p>
          <ul v-if="resultado.apuestas?.length">
            <li v-for="(a, i) in resultado.apuestas" :key="i">
              {{ nombre(a) }} · {{ a.monto }} apostadas · {{ a.premio }} pagadas
            </li>
          </ul>
        </div>
      </aside>
    </div>
  </LayoutJugador>
</template>

<style scoped>
h1,
h2 {
  font-family: var(--fuente-display);
}
h1 {
  font-size: var(--texto-3xl);
  margin-bottom: var(--espacio-4);
}
.mesa {
  display: grid;
  gap: var(--espacio-4);
  margin-top: var(--espacio-4);
}
section,
aside {
  min-width: 0;
  background: var(--color-mesa);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  padding: var(--espacio-4);
}
aside {
  display: grid;
  align-content: start;
  gap: var(--espacio-2);
}
input {
  display: block;
  width: 8rem;
  margin-block: var(--espacio-2);
}
.numeros,
.externas {
  display: grid;
  gap: var(--espacio-1);
  margin-block: var(--espacio-3);
}
.numeros {
  grid-template-columns: repeat(6, minmax(0, 1fr));
}
.externas {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}
button,
input {
  color: var(--color-marfil);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  background: var(--color-fieltro);
  padding: var(--espacio-2);
}
button:not(:disabled) {
  cursor: pointer;
}
.rojo {
  background: #a92236;
}
.negro {
  background: #202321;
}
.verde {
  background: #1b6746;
}
ul {
  padding: 0;
  list-style: none;
}
li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--espacio-2);
}
@media (min-width: 50rem) {
  .mesa {
    grid-template-columns: minmax(0, 2fr) minmax(16rem, 1fr);
  }
  .numeros {
    grid-template-columns: repeat(9, minmax(0, 1fr));
  }
}
</style>
