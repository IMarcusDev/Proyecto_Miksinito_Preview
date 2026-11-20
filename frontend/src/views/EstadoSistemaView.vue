<script setup lang="ts">
/** Estado del sistema: salud de cada microservicio según el API Gateway (/api/salud). */
import { RefreshCw } from 'lucide-vue-next'
import { computed, ref, watch } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import FilaServicio from '@/components/estado/FilaServicio.vue'
import LayoutPublico from '@/components/layout/LayoutPublico.vue'
import FichaCasino, { type TonoFicha } from '@/components/marca/FichaCasino.vue'
import { useSondeo } from '@/composables/useSondeo'
import { GRUPOS_SERVICIOS, TOTAL_SERVICIOS } from '@/constants/servicios'
import { consultarSaludSistema } from '@/services/salud'
import { formatearHora } from '@/utils/formato'

const INTERVALO_MS = 15_000

const { datos, error, cargando, ultimaActualizacion, actualizar } = useSondeo(
  consultarSaludSistema,
  INTERVALO_MS,
)

const operativos = computed(
  () => Object.values(datos.value?.servicios ?? {}).filter((s) => s.estado === 'ok').length,
)

const resumen = computed<{ tono: TonoFicha; titulo: string; detalle: string }>(() => {
  if (error.value) {
    return {
      tono: 'peligro',
      titulo: 'Sin conexión con la plataforma',
      detalle:
        'El API Gateway no respondió, así que no es posible conocer el estado de los servicios.',
    }
  }
  if (!datos.value) {
    return { tono: 'oro', titulo: 'Consultando servicios', detalle: 'Un momento, por favor.' }
  }
  if (datos.value.estado === 'ok') {
    return {
      tono: 'exito',
      titulo: 'Todos los servicios responden',
      detalle: `Los ${TOTAL_SERVICIOS} servicios y sus bases de datos están operativos.`,
    }
  }
  return {
    tono: 'advertencia',
    titulo: 'Algunos servicios no responden',
    detalle: `${operativos.value} de ${TOTAL_SERVICIOS} servicios operativos. Las funciones que dependen de los demás pueden fallar.`,
  }
})

/** La ficha gira una vez por cada consulta terminada: única animación de la pantalla. */
const giro = ref(0)
watch(ultimaActualizacion, () => {
  giro.value += 1
})
</script>

<template>
  <LayoutPublico>
    <section class="resumen" aria-labelledby="titulo-estado">
      <FichaCasino :key="giro" :tono="resumen.tono" :tamano="112" :girando="giro > 0" />
      <div class="resumen__texto">
        <p class="resumen__contexto">Estado del sistema</p>
        <h1 id="titulo-estado" class="resumen__titulo">{{ resumen.titulo }}</h1>
        <p class="resumen__detalle" aria-live="polite">{{ resumen.detalle }}</p>
        <div class="resumen__pie">
          <BotonBase variante="secundario" tamano="sm" :cargando="cargando" @click="actualizar">
            <template #icono><RefreshCw :size="16" aria-hidden="true" /></template>
            Actualizar ahora
          </BotonBase>
          <p v-if="ultimaActualizacion" class="resumen__hora">
            Última consulta a las
            <time class="cifra" :datetime="ultimaActualizacion.toISOString()">
              {{ formatearHora(ultimaActualizacion) }}
            </time>
            (hora de Ecuador). Se actualiza cada {{ INTERVALO_MS / 1000 }} segundos.
          </p>
        </div>
      </div>
    </section>

    <AvisoBanner v-if="error" class="estado__aviso" tono="peligro" :titulo="error.mensaje">
      Comprueba que el stack esté levantado con <code>make up</code> y que el gateway escuche en el
      puerto 8000.
      <template v-if="error.idSolicitud">
        Identificador de la solicitud: <code>{{ error.idSolicitud }}</code
        >.
      </template>
    </AvisoBanner>

    <div class="grupos">
      <section v-for="grupo in GRUPOS_SERVICIOS" :key="grupo.titulo" class="grupo">
        <h2 class="grupo__titulo">{{ grupo.titulo }}</h2>
        <ul class="grupo__lista">
          <FilaServicio
            v-for="servicio in grupo.servicios"
            :key="servicio.id"
            :servicio="servicio"
            :salud="datos?.servicios[servicio.id]"
          />
        </ul>
      </section>
    </div>

    <p v-if="datos" class="estado__version">
      API Gateway versión <span class="cifra">{{ datos.version_gateway }}</span>
    </p>
  </LayoutPublico>
</template>

<style scoped>
.resumen {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--espacio-6) var(--espacio-8);
  padding: var(--espacio-8) var(--espacio-6);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background:
    radial-gradient(120% 140% at 0% 0%, var(--color-tapete-claro) 0%, transparent 55%),
    linear-gradient(135deg, var(--color-tapete) 0%, #0a3d28 100%);
  box-shadow: var(--sombra-elevada);
}
.resumen__texto {
  flex: 1 1 22rem;
  min-width: 0;
}
.resumen__contexto {
  color: var(--color-oro-claro);
  font-size: var(--texto-sm);
  font-weight: 600;
}
.resumen__titulo {
  margin-top: var(--espacio-2);
  font-family: var(--fuente-display);
  font-size: var(--texto-3xl);
  font-weight: 700;
  letter-spacing: 0.01em;
}
.resumen__detalle {
  max-width: 38rem;
  margin-top: var(--espacio-3);
  color: color-mix(in srgb, var(--color-marfil) 80%, transparent);
  font-size: var(--texto-lg);
}
.resumen__pie {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--espacio-3) var(--espacio-5);
  margin-top: var(--espacio-6);
}
.resumen__hora {
  max-width: 30rem;
  color: color-mix(in srgb, var(--color-marfil) 65%, transparent);
  font-size: var(--texto-sm);
}

.estado__aviso {
  margin-top: var(--espacio-6);
}
.estado__aviso code {
  color: var(--color-marfil);
}

.grupos {
  display: grid;
  gap: var(--espacio-8);
  margin-top: var(--espacio-10);
}
.grupo__titulo {
  margin-bottom: var(--espacio-3);
  font-family: var(--fuente-display);
  font-size: var(--texto-xl);
  font-weight: 600;
  color: var(--color-oro-claro);
}
.grupo__lista {
  margin: 0;
  padding: 0;
  list-style: none;
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  background: var(--color-mesa);
}

.estado__version {
  margin-top: var(--espacio-8);
  color: var(--color-salvia-tenue);
  font-size: var(--texto-sm);
}

@media (min-width: 48rem) {
  .resumen {
    padding: var(--espacio-10) var(--espacio-10);
  }
}
</style>
