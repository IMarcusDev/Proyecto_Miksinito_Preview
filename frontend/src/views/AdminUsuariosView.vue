<script setup lang="ts">
import { onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutGestion from '@/components/layout/LayoutGestion.vue'
import {
  cambiarEstado,
  jugadores,
  type AccionCuenta,
  type JugadorResumen,
} from '@/services/gestion'
import { erroresDe } from '@/utils/errores'

const resultados = ref<JugadorResumen[]>([])
const buscar = ref('')
const filtro = ref('')
const pagina = ref(1)
const error = ref<string | null>(null)
const guardado = ref('')
const ocupado = ref(false)
const elegido = ref<{ jugador: JugadorResumen; accion: AccionCuenta }>()
const motivo = ref('')

async function cargar(nuevaPagina = 1): Promise<void> {
  ocupado.value = true
  error.value = ''
  try {
    resultados.value = await jugadores(filtro.value, nuevaPagina)
    pagina.value = nuevaPagina
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupado.value = false
  }
}

function seleccionar(jugador: JugadorResumen, accion: AccionCuenta): void {
  elegido.value = { jugador, accion }
  motivo.value = ''
  guardado.value = ''
}

async function confirmar(): Promise<void> {
  if (!elegido.value || !motivo.value.trim()) return
  const { jugador, accion } = elegido.value
  ocupado.value = true
  error.value = ''
  try {
    await cambiarEstado(jugador.id_usuario, accion, motivo.value.trim())
    guardado.value = accion === 'suspender' ? 'Cuenta suspendida.' : 'Cuenta reactivada.'
    elegido.value = undefined
    await cargar(pagina.value)
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupado.value = false
  }
}

function buscarJugadores(): void {
  filtro.value = buscar.value
  void cargar()
}

onMounted(() => void cargar())
</script>

<template>
  <LayoutGestion>
    <h1>Jugadores</h1>
    <form class="acciones" @submit.prevent="buscarJugadores">
      <label for="buscar-jugador">Alias, cédula o últimos cuatro dígitos</label>
      <input id="buscar-jugador" v-model="buscar" type="search" maxlength="80" />
      <BotonBase type="submit" :disabled="ocupado">Buscar</BotonBase>
    </form>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <p v-if="guardado" role="status">{{ guardado }}</p>
    <p v-if="!ocupado && !resultados.length">Sin jugadores para esta búsqueda.</p>
    <ul class="jugadores">
      <li v-for="jugador in resultados" :key="jugador.id_usuario" class="acciones">
        <strong>{{ jugador.nombre_usuario }}</strong>
        <span>{{ jugador.cedula }}</span>
        <span>{{ jugador.estado.replace(/_/g, ' ') }}</span>
        <BotonBase
          v-if="jugador.estado === 'activa' || jugador.estado === 'suspendida'"
          variante="secundario"
          :disabled="ocupado"
          @click="seleccionar(jugador, jugador.estado === 'activa' ? 'suspender' : 'reactivar')"
        >
          {{ jugador.estado === 'activa' ? 'Suspender' : 'Reactivar' }}
        </BotonBase>
        <form
          v-if="elegido?.jugador.id_usuario === jugador.id_usuario"
          class="motivo"
          @submit.prevent="confirmar"
        >
          <label for="motivo-estado"
            >Motivo para {{ elegido.accion }} a {{ jugador.nombre_usuario }}</label
          >
          <textarea id="motivo-estado" v-model="motivo" required maxlength="250" rows="2" />
          <div class="acciones">
            <BotonBase type="submit" :disabled="ocupado || !motivo.trim()">Confirmar</BotonBase>
            <BotonBase variante="secundario" :disabled="ocupado" @click="elegido = undefined"
              >Cancelar</BotonBase
            >
          </div>
        </form>
      </li>
    </ul>
    <div class="acciones">
      <BotonBase v-if="pagina > 1" :disabled="ocupado" @click="cargar(pagina - 1)"
        >Anterior</BotonBase
      >
      <BotonBase v-if="resultados.length === 25" :disabled="ocupado" @click="cargar(pagina + 1)"
        >Siguiente</BotonBase
      >
    </div>
  </LayoutGestion>
</template>

<style scoped>
.acciones {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: center;
}
.jugadores {
  padding-inline: 0;
}
.jugadores li {
  border-bottom: 1px solid var(--color-salvia);
  padding-block: 0.75rem;
  overflow-wrap: anywhere;
}
.motivo {
  display: grid;
  gap: 0.5rem;
  flex-basis: 100%;
}
</style>
