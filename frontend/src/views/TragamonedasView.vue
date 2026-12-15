<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import { RUTAS } from '@/router/nombres'
import { ErrorApi } from '@/services/http'
import * as api from '@/services/juegos'
import { useBilleteraStore } from '@/stores/billetera'
import { erroresDe } from '@/utils/errores'
import { formatearFichas } from '@/utils/formato'

const billetera = useBilleteraStore()
const juego = ref<api.Juego>()
const sesion = ref<api.SesionJuego>()
const pendiente = ref<api.SolicitudApuesta>()
const resultado = ref<api.ResultadoApuesta>()
const ultimas = ref<{ id: string; monto: number }[]>([])
const monto = ref(50)
const montoJugado = ref(0)
const girando = ref(false)
const error = ref<string | null>(null)
const min = computed(() => juego.value?.apuesta_minima ?? 10)
const max = computed(() => juego.value?.apuesta_maxima ?? 500)
const opciones = computed(() =>
  [...new Set([min.value, 50, 100, max.value])].filter(
    (valor) => valor >= min.value && valor <= max.value,
  ),
)
const saldo = computed(() => resultado.value?.saldo)
const limite = computed(() => {
  if (!saldo.value || saldo.value.apostado_hoy * 100 < saldo.value.limite_apuestas * 80) return null
  return saldo.value.apostado_hoy >= saldo.value.limite_apuestas
    ? 'Alcanzaste el límite diario de apuestas. Podrás volver a jugar a las 00:00 de Ecuador.'
    : 'Ya consumiste al menos el 80 % de tu límite diario de apuestas.'
})
const rodillos = computed(() => resultado.value?.resultado ?? ['—', '—', '—'])
const mayor = computed(() => juego.value?.pagos[0])
const mensaje = computed(() => {
  if (!resultado.value) return ''
  if (resultado.value.estado_partida === 'anulada')
    return 'Partida anulada. Se devolvió la apuesta.'
  return resultado.value.premio > 0
    ? `Ganaste ${formatearFichas(resultado.value.premio)} fichas`
    : 'Sin premio en esta tirada'
})

onMounted(async () => {
  try {
    const catalogo = await api.consultarCatalogo()
    juego.value = catalogo.find(
      (entrada) => entrada.nombre_juego === 'Tragamonedas' && entrada.habilitado,
    )
    if (!juego.value) {
      error.value = 'El tragamonedas no está disponible.'
      return
    }
    monto.value = Math.max(min.value, Math.min(max.value, monto.value))
    sesion.value = await api.iniciarSesionJuego()
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  }
})

async function girar(): Promise<void> {
  if (!juego.value || girando.value) return
  if (!pendiente.value && !Number.isInteger(monto.value)) {
    error.value = 'Indica un número entero de fichas.'
    return
  }
  girando.value = true
  error.value = null
  try {
    if (!pendiente.value) {
      sesion.value ??= await api.iniciarSesionJuego()
      pendiente.value = {
        id_juego: juego.value.id_juego,
        id_sesion: sesion.value.id_sesion,
        id_partida: crypto.randomUUID(),
        monto: monto.value,
      }
    }
    const partida = await api.apostar(pendiente.value)
    montoJugado.value = pendiente.value.monto
    pendiente.value = undefined
    resultado.value = partida
    if (partida.estado_partida === 'cerrada') {
      ultimas.value = [
        { id: partida.id_partida, monto: partida.premio - montoJugado.value },
        ...ultimas.value,
      ].slice(0, 6)
    }
    await billetera.cargar().catch(() => undefined)
  } catch (fallo) {
    if (
      fallo instanceof ErrorApi &&
      [400, 401, 403, 404, 409, 422].includes(fallo.estadoHttp ?? 0)
    ) {
      pendiente.value = undefined
      if (fallo.codigo === 'SESION_CERRADA') sesion.value = undefined
    }
    error.value = erroresDe(fallo, {}).general
  } finally {
    girando.value = false
  }
}
</script>

<template>
  <LayoutJugador>
    <nav aria-label="Ubicación">
      <RouterLink :to="{ name: RUTAS.lobby }">Lobby</RouterLink> / Tragamonedas
    </nav>
    <header><h1>Tragamonedas</h1></header>
    <div class="tablero">
      <section class="maquina" aria-label="Rodillos">
        <p v-if="mayor" class="premio-mayor">
          {{ mayor.combinacion.split('-').join(' · ') }} ×{{ mayor.multiplicador }}
        </p>
        <div class="carcasa" :class="{ girando }" :aria-busy="girando">
          <div v-for="(simbolo, indice) in rodillos" :key="indice" class="rodillo">
            <span>{{ simbolo }}</span>
          </div>
        </div>
        <p v-if="mensaje" class="resultado" role="status">{{ mensaje }}</p>
        <div v-if="ultimas.length" class="ultimas">
          <p>Últimas jugadas</p>
          <ul>
            <li v-for="jugada in ultimas" :key="jugada.id">
              {{ jugada.monto > 0 ? '+' : '' }}{{ formatearFichas(jugada.monto) }}
            </li>
          </ul>
        </div>
      </section>

      <aside class="apuesta" aria-labelledby="titulo-apuesta">
        <h2 id="titulo-apuesta">Tu apuesta</h2>
        <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
        <AvisoBanner v-if="limite" tono="advertencia">{{ limite }}</AvisoBanner>
        <form v-if="juego" novalidate @submit.prevent="girar">
          <label for="apuesta-fichas">Fichas por tirada</label>
          <input
            id="apuesta-fichas"
            v-model.number="monto"
            type="number"
            :min="min"
            :max="max"
            :disabled="girando || Boolean(pendiente)"
            required
          />
          <div class="opciones">
            <button
              v-for="valor in opciones"
              :key="valor"
              type="button"
              :aria-pressed="monto === valor"
              :disabled="girando || Boolean(pendiente)"
              @click="monto = valor"
            >
              {{ valor === max ? 'Máx.' : valor }}
            </button>
          </div>
          <BotonBase tipo="submit" tamano="lg" bloque :cargando="girando">
            {{ pendiente ? 'Reintentar tirada' : 'Girar' }}
          </BotonBase>
        </form>
        <dl v-if="resultado?.estado_partida === 'cerrada'" class="resumen" aria-live="polite">
          <div>
            <dt>Apuesta</dt>
            <dd>−{{ formatearFichas(montoJugado) }}</dd>
          </div>
          <div>
            <dt>Premio</dt>
            <dd>+{{ formatearFichas(resultado.premio) }}</dd>
          </div>
          <div v-if="saldo">
            <dt>Saldo actualizado</dt>
            <dd>{{ formatearFichas(saldo.saldo_regular + saldo.saldo_promocional) }}</dd>
          </div>
        </dl>
        <section v-if="juego?.pagos.length" class="pagos" aria-labelledby="titulo-pagos">
          <h3 id="titulo-pagos">Tabla de pagos</h3>
          <dl>
            <div v-for="pago in juego.pagos" :key="pago.combinacion">
              <dt>{{ pago.descripcion ?? pago.combinacion }}</dt>
              <dd>×{{ pago.multiplicador }}</dd>
            </div>
          </dl>
        </section>
      </aside>
    </div>
  </LayoutJugador>
</template>

<style scoped>
nav {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
nav a {
  color: var(--color-oro-claro);
}
h1,
h2,
.premio-mayor,
.rodillo {
  font-family: var(--fuente-display);
}
h1 {
  font-size: var(--texto-3xl);
  margin: var(--espacio-3) 0 var(--espacio-5);
}
h2 {
  font-size: var(--texto-xl);
}
.tablero {
  display: grid;
  gap: var(--espacio-5);
}
.maquina,
.apuesta {
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  min-width: 0;
}
.maquina {
  display: grid;
  align-content: center;
  justify-items: center;
  gap: var(--espacio-5);
  padding: clamp(1rem, 4vw, 3rem);
  background: radial-gradient(ellipse at center, #13583d, #09271c);
}
.premio-mayor {
  color: var(--color-oro-claro);
  font-size: clamp(1.35rem, 3.5vw, 2.25rem);
  font-weight: 700;
}
.carcasa {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  width: min(100%, 35rem);
  gap: clamp(0.45rem, 1.8vw, 1.1rem);
  background: #a71d2b;
  border: 3px solid var(--color-oro);
  border-radius: var(--radio-lg);
  padding: clamp(0.55rem, 2vw, 1.5rem);
}
.rodillo {
  display: grid;
  place-items: center;
  overflow: hidden;
  aspect-ratio: 3 / 4;
  background: #f8f4e9;
  color: #a71d2b;
  border-radius: var(--radio-md);
  font-size: clamp(1.1rem, 4.5vw, 3.5rem);
  font-weight: 700;
}
.girando span {
  animation: rodar 0.19s ease-in infinite;
}
@keyframes rodar {
  from {
    transform: translateY(-100%);
    opacity: 0.3;
  }
  to {
    transform: translateY(100%);
    opacity: 0.3;
  }
}
.resultado {
  color: var(--color-oro-claro);
  text-align: center;
  font-weight: 700;
}
.ultimas {
  justify-self: start;
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.ultimas ul {
  display: flex;
  flex-wrap: wrap;
  gap: var(--espacio-2);
  padding: 0;
  margin: var(--espacio-2) 0 0;
  list-style: none;
}
.ultimas li {
  padding: 0.2rem 0.5rem;
  border-radius: var(--radio-md);
  color: var(--color-oro-claro);
  background: var(--color-oro-velo);
}
.apuesta {
  display: grid;
  align-content: start;
  gap: var(--espacio-4);
  padding: var(--espacio-5);
  background: var(--color-mesa);
}
form {
  display: grid;
  gap: var(--espacio-3);
}
input,
.opciones button {
  min-width: 0;
  padding: var(--espacio-2);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  background: var(--color-fieltro);
  color: var(--color-marfil);
}
input {
  text-align: center;
  font-size: var(--texto-lg);
}
.opciones {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--espacio-2);
}
.opciones [aria-pressed='true'] {
  border-color: var(--color-oro);
  color: var(--color-oro-claro);
}
.pagos h3 {
  font-weight: 700;
}
dl {
  margin: 0;
}
dl div {
  display: flex;
  justify-content: space-between;
  gap: var(--espacio-2);
  padding-block: var(--espacio-2);
  border-bottom: 1px solid var(--color-borde);
}
dd {
  margin: 0;
  color: var(--color-oro-claro);
}
@media (min-width: 55rem) {
  .tablero {
    grid-template-columns: minmax(0, 1fr) minmax(17rem, 22rem);
  }
}
@media (prefers-reduced-motion: reduce) {
  .girando span {
    animation: none;
  }
}
</style>
