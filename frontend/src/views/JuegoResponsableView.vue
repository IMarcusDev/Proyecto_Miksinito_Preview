<script setup lang="ts">
import { onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import {
  activarPausa,
  cambiarLimite,
  consultarJuegoResponsable,
  type DuracionPausa,
  type TipoLimite,
} from '@/services/juegoResponsable'
import { erroresDe } from '@/utils/errores'

const estado = ref<Awaited<ReturnType<typeof consultarJuegoResponsable>> | null>(null)
const valores = ref<Partial<Record<TipoLimite, number>>>({})
const duracion = ref<DuracionPausa>('24h')
const confirmado = ref(false)
const ocupado = ref(false)
const error = ref<string | null>(null)
const estadoGuardado = ref('')

const nombres: Record<TipoLimite, string> = {
  compras_diarias: 'Compras por día',
  apuesta_diaria: 'Fichas regulares apostadas por día',
  tiempo_sesion: 'Minutos por sesión de juego',
}

const fechaEcuador = new Intl.DateTimeFormat('es-EC', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'America/Guayaquil',
})

async function ejecutar(accion?: () => Promise<void>, mensaje = ''): Promise<void> {
  ocupado.value = true
  error.value = ''
  estadoGuardado.value = ''
  try {
    await accion?.()
    estado.value = await consultarJuegoResponsable()
    for (const limite of estado.value.limites) {
      valores.value[limite.tipo] = limite.pendiente ?? limite.vigente
    }
    estadoGuardado.value = mensaje
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupado.value = false
  }
}

function guardar(tipo: TipoLimite): void {
  const valor = valores.value[tipo]
  if (valor === undefined) return
  void ejecutar(async () => {
    await cambiarLimite(tipo, valor)
  }, 'Límite guardado.')
}

onMounted(() => void ejecutar())
</script>

<template>
  <LayoutJugador>
    <h1>Juego responsable</h1>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <p v-if="estadoGuardado" role="status">{{ estadoGuardado }}</p>
    <p v-if="ocupado && !estado" role="status">Cargando límites…</p>
    <template v-if="estado">
      <section aria-labelledby="titulo-limites">
        <h2 id="titulo-limites">Tus límites</h2>
        <p>Las reducciones son inmediatas. Los aumentos se aplican después de 24 horas.</p>
        <p>Los límites diarios se reinician a las 00:00 de Ecuador.</p>
        <form
          v-for="limite in estado.limites"
          :key="limite.tipo"
          class="limite"
          @submit.prevent="guardar(limite.tipo)"
        >
          <label :for="limite.tipo">{{ nombres[limite.tipo] }}</label>
          <p v-if="limite.tipo === 'compras_diarias'">
            {{ estado.compras_hoy }} de {{ limite.vigente }} compras hoy
          </p>
          <p v-else-if="limite.tipo === 'apuesta_diaria'">
            {{ estado.apostado_hoy }} de {{ limite.vigente }} fichas regulares hoy
          </p>
          <p v-else>Límite vigente de {{ limite.vigente }} minutos</p>
          <AvisoBanner
            v-if="limite.tipo === 'apuesta_diaria' && estado.apostado_hoy >= limite.vigente * 0.8"
            tono="advertencia"
          >
            {{
              estado.apostado_hoy >= limite.vigente
                ? 'Alcanzaste tu límite diario de apuestas.'
                : 'Ya consumiste al menos el 80 % del límite diario de apuestas.'
            }}
          </AvisoBanner>
          <p v-if="limite.desde">
            Cambio a {{ limite.pendiente }} el {{ fechaEcuador.format(new Date(limite.desde)) }}
          </p>
          <div class="acciones">
            <input
              :id="limite.tipo"
              v-model.number="valores[limite.tipo]"
              type="number"
              :min="limite.minimo"
              :max="limite.maximo"
              required
            />
            <BotonBase type="submit" :disabled="ocupado">Guardar límite</BotonBase>
          </div>
        </form>
      </section>
      <section aria-labelledby="titulo-pausa">
        <h2 id="titulo-pausa">Pausa voluntaria</h2>
        <AvisoBanner v-if="estado.pausa_hasta" tono="advertencia">
          Tu pausa termina el {{ fechaEcuador.format(new Date(estado.pausa_hasta)) }}.
        </AvisoBanner>
        <form
          v-else
          class="limite"
          @submit.prevent="ejecutar(() => activarPausa(duracion), 'Pausa activada.')"
        >
          <p>
            Durante la pausa no podrás jugar ni comprar fichas. La pausa termina automáticamente.
          </p>
          <label for="duracion-pausa">Duración</label>
          <select id="duracion-pausa" v-model="duracion">
            <option value="24h">24 horas</option>
            <option value="7d">7 días</option>
            <option value="30d">30 días</option>
          </select>
          <label
            ><input v-model="confirmado" type="checkbox" required /> Confirmo que la pausa no se
            puede cancelar.</label
          >
          <BotonBase type="submit" :disabled="ocupado || !confirmado">Activar pausa</BotonBase>
        </form>
      </section>
    </template>
  </LayoutJugador>
</template>

<style scoped>
.limite {
  display: grid;
  gap: 0.5rem;
  margin-block: 1rem 1.5rem;
  max-width: 36rem;
}
.limite p {
  margin: 0;
}
.acciones {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
}
input[type='number'],
select {
  max-width: 10rem;
  padding: 0.5rem;
}
</style>
