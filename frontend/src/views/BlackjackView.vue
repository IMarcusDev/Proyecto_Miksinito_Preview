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

const billetera = useBilleteraStore()
const juego = ref<api.Juego>()
const sesion = ref<api.SesionJuego>()
const monto = ref(100)
const partida = ref<api.ResultadoApuesta>()
const pendiente = ref<api.SolicitudApuesta>()
const accionPendiente = ref<{ tipo: api.AccionBlackjack; revision: number }>()
const ocupada = ref(false)
const error = ref<string | null>(null)
const limiteRechazado = ref(false)
const mano = computed(() => partida.value?.mano)
const enCurso = computed(() => partida.value?.estado_partida === 'en_curso')
const saldoTotal = computed(() => {
  const saldo = partida.value?.saldo
  return saldo ? saldo.saldo_regular + saldo.saldo_promocional : null
})
const mensajes = {
  en_curso: 'Tu turno',
  natural: 'Blackjack natural',
  ganadora: 'Ganaste la mano',
  perdida: 'La banca gana',
  empate: 'Empate',
}

async function mostrar(respuesta: api.ResultadoApuesta): Promise<void> {
  partida.value = respuesta
  await billetera.cargar().catch(() => undefined)
}

onMounted(async () => {
  ocupada.value = true
  try {
    juego.value = (await api.consultarCatalogo()).find(
      (item) => item.nombre_juego === 'Blackjack' && item.habilitado,
    )
    if (!juego.value) {
      error.value = 'Blackjack no está disponible.'
      return
    }
    sesion.value = await api.iniciarSesionJuego()
    const activa = await api.manoActiva(sesion.value.id_sesion)
    if (activa) await mostrar(activa)
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupada.value = false
  }
})

async function repartir(): Promise<void> {
  if (!juego.value || ocupada.value || enCurso.value) return
  ocupada.value = true
  error.value = null
  try {
    if (!pendiente.value) {
      sesion.value ??= await api.iniciarSesionJuego()
      pendiente.value = {
        id_partida: crypto.randomUUID(),
        id_sesion: sesion.value.id_sesion,
        id_juego: juego.value.id_juego,
        monto: monto.value,
      }
    }
    const res = await api.apostar(pendiente.value)
    pendiente.value = undefined
    await mostrar(res)
  } catch (fallo) {
    if (
      fallo instanceof ErrorApi &&
      fallo.estadoHttp &&
      fallo.estadoHttp < 500 &&
      fallo.estadoHttp !== 429
    ) {
      pendiente.value = undefined
      if (fallo.codigo === 'SESION_CERRADA') sesion.value = undefined
      if (fallo.codigo === 'MANO_EN_CURSO' && sesion.value) {
        const activa = await api.manoActiva(sesion.value.id_sesion).catch(() => null)
        if (activa) await mostrar(activa)
      }
    }
    limiteRechazado.value = fallo instanceof ErrorApi && fallo.codigo === 'LIMITE_APUESTAS'
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupada.value = false
  }
}

async function actuar(tipo: api.AccionBlackjack): Promise<void> {
  if (!partida.value || ocupada.value || !enCurso.value) return
  const id = partida.value.id_partida
  ocupada.value = true
  error.value = null
  const accion = (accionPendiente.value ??= { tipo, revision: partida.value.revision_mano })
  try {
    const res = await api.actuarBlackjack(id, accion.tipo, accion.revision)
    accionPendiente.value = undefined
    await mostrar(res)
  } catch (fallo) {
    if (fallo instanceof ErrorApi && fallo.estadoHttp === 409) {
      accionPendiente.value = undefined
      const actual = await api.consultarPartida(id).catch(() => undefined)
      if (actual) await mostrar(actual)
    }
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupada.value = false
  }
}
</script>

<template>
  <LayoutJugador>
    <h1>Blackjack</h1>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <div v-if="juego" class="mesa">
      <section class="tapete" aria-label="Mesa de blackjack">
        <h2>
          Banca <span v-if="mano?.puntos_banca != null">· {{ mano.puntos_banca }}</span>
        </h2>
        <div v-if="mano" class="cartas">
          <span v-for="(carta, i) in mano.banca" :key="i" class="carta">{{ carta }}</span>
          <span v-if="enCurso" class="carta boca-abajo" role="img" aria-label="Carta oculta"
            >?</span
          >
        </div>
        <h2>
          Tu mano <span v-if="mano">· {{ mano.puntos_jugador }}</span>
        </h2>
        <div v-if="mano" class="cartas">
          <span v-for="(carta, i) in mano.jugador" :key="i" class="carta">{{ carta }}</span>
        </div>
        <p v-if="partida" role="status">
          {{
            partida.estado_partida === 'anulada'
              ? 'Partida anulada. Apuesta devuelta.'
              : mano
                ? mensajes[mano.desenlace]
                : 'Preparando la mano'
          }}
        </p>
      </section>
      <aside>
        <h2>Blackjack europeo</h2>
        <AvisoLimiteApuesta
          :saldo="partida?.saldo"
          :rechazado="Boolean(error && limiteRechazado)"
        />
        <p>La banca pide carta hasta 16 y se planta con 17.</p>
        <p v-if="saldoTotal !== null">Saldo actualizado {{ formatearFichas(saldoTotal) }}</p>
        <p v-if="partida?.estado_partida === 'cerrada'">
          Premio {{ formatearFichas(partida.premio) }} fichas
        </p>
        <div v-if="enCurso" class="acciones">
          <BotonBase
            v-if="accionPendiente"
            :cargando="ocupada"
            @click="actuar(accionPendiente.tipo)"
            >Reintentar acción</BotonBase
          >
          <template v-else>
            <BotonBase :deshabilitado="ocupada" @click="actuar('pedir')">Pedir carta</BotonBase>
            <BotonBase :deshabilitado="ocupada" @click="actuar('plantarse')">Plantarse</BotonBase>
            <BotonBase variante="secundario" :deshabilitado="ocupada" @click="actuar('abandonar')"
              >Abandonar mano</BotonBase
            >
          </template>
        </div>
        <form v-else @submit.prevent="repartir">
          <label for="mano-apuesta">Fichas por mano</label>
          <input
            id="mano-apuesta"
            v-model.number="monto"
            type="number"
            :min="juego.apuesta_minima"
            :max="juego.apuesta_maxima"
            required
            :disabled="ocupada || !!pendiente"
          />
          <BotonBase tipo="submit" :cargando="ocupada">{{
            pendiente ? 'Reintentar reparto' : 'Repartir cartas'
          }}</BotonBase>
        </form>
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
.tapete,
aside {
  padding: var(--espacio-4);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  min-width: 0;
}
.tapete {
  background: radial-gradient(ellipse at center, #13583d, #09271c);
}
aside {
  background: var(--color-mesa);
}
form,
.acciones {
  display: grid;
  gap: var(--espacio-3);
  margin-top: var(--espacio-3);
}
input {
  width: 9rem;
  color: var(--color-marfil);
  background: var(--color-fieltro);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  padding: var(--espacio-2);
}
.cartas {
  display: flex;
  flex-wrap: wrap;
  gap: var(--espacio-2);
  margin-block: var(--espacio-3);
}
.carta {
  display: grid;
  place-items: center;
  width: clamp(2.5rem, 8vw, 4.75rem);
  aspect-ratio: 3 / 4;
  border-radius: var(--radio-md);
  background: #f8f4e9;
  color: #21191a;
  font-size: clamp(1rem, 3vw, 2rem);
  font-weight: 700;
}
.boca-abajo {
  background: #873440;
  color: var(--color-oro-claro);
}
@media (min-width: 50rem) {
  .mesa {
    grid-template-columns: minmax(0, 2fr) minmax(16rem, 1fr);
  }
}
</style>
