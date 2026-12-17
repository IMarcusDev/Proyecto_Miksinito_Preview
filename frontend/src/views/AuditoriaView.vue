<script setup lang="ts">
import { onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutGestion from '@/components/layout/LayoutGestion.vue'
import {
  consultarEventos,
  exportarEventos,
  registrarObservacion,
  verificarCadena,
  type FiltroAuditoria,
} from '@/services/auditoria'
import { erroresDe } from '@/utils/errores'

const filtros = ref<FiltroAuditoria>({})
const activos = ref<FiltroAuditoria>({})
const resultado = ref<Awaited<ReturnType<typeof consultarEventos>>>()
const cadena = ref<Awaited<ReturnType<typeof verificarCadena>>>()
const observacion = ref('')
const seleccionado = ref('')
const error = ref<string | null>(null)
const mensaje = ref('')
const ocupado = ref(false)
const fecha = new Intl.DateTimeFormat('es-EC', {
  dateStyle: 'short',
  timeStyle: 'medium',
  timeZone: 'America/Guayaquil',
})

async function ejecutar(accion: () => Promise<void>): Promise<void> {
  ocupado.value = true
  error.value = ''
  mensaje.value = ''
  try {
    await accion()
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  } finally {
    ocupado.value = false
  }
}

function cargar(pagina = 1): void {
  void ejecutar(async () => {
    resultado.value = await consultarEventos(activos.value, pagina)
  })
}

function filtrar(): void {
  activos.value = {
    id_usuario: filtros.value.id_usuario?.trim() || undefined,
    tipo_evento: filtros.value.tipo_evento || undefined,
    desde: filtros.value.desde ? `${filtros.value.desde}T00:00:00-05:00` : undefined,
    hasta: filtros.value.hasta ? `${filtros.value.hasta}T23:59:59.999999-05:00` : undefined,
  }
  cargar()
}

function observar(evento: string): void {
  seleccionado.value = evento
  observacion.value = ''
}

function guardar(): void {
  void ejecutar(async () => {
    await registrarObservacion(seleccionado.value, observacion.value.trim())
    seleccionado.value = ''
    mensaje.value = 'Observación registrada.'
  })
}

onMounted(() => cargar())
</script>

<template>
  <LayoutGestion>
    <h1>Bitácora de auditoría</h1>
    <form class="filtros" @submit.prevent="filtrar">
      <label>ID de usuario <input v-model="filtros.id_usuario" type="text" maxlength="36" /></label>
      <label
        >Tipo de evento
        <input v-model="filtros.tipo_evento" type="text" list="tipos-evento" maxlength="50" />
        <datalist id="tipos-evento">
          <option value="alerta_limite">Alertas de límite</option>
          <option value="bloqueo_limite">Bloqueos de límite</option>
          <option value="pausa_cuenta">Pausas voluntarias</option>
          <option value="observacion_auditoria">Observaciones de revisión</option>
          <option value="exportacion_reporte">Exportaciones</option>
          <option value="intento_no_autorizado">Intentos no autorizados</option>
        </datalist>
      </label>
      <label>Desde <input v-model="filtros.desde" type="date" :max="filtros.hasta" /></label>
      <label>Hasta <input v-model="filtros.hasta" type="date" :min="filtros.desde" /></label>
      <BotonBase type="submit" :disabled="ocupado">Aplicar filtros</BotonBase>
    </form>
    <div class="acciones">
      <BotonBase
        variante="secundario"
        :disabled="ocupado"
        @click="
          ejecutar(async () => {
            cadena = await verificarCadena()
          })
        "
      >
        Verificar cadena
      </BotonBase>
      <BotonBase
        variante="secundario"
        :disabled="ocupado"
        @click="ejecutar(() => exportarEventos('csv', activos))"
      >
        Exportar CSV
      </BotonBase>
      <BotonBase
        variante="secundario"
        :disabled="ocupado"
        @click="ejecutar(() => exportarEventos('pdf', activos))"
      >
        Exportar PDF
      </BotonBase>
    </div>
    <AvisoBanner v-if="error" tono="peligro">{{ error }}</AvisoBanner>
    <p v-if="mensaje" role="status">{{ mensaje }}</p>
    <AvisoBanner v-if="cadena" :tono="cadena.integra ? 'informacion' : 'peligro'">
      {{
        cadena.integra
          ? `Cadena íntegra · ${cadena.total_eventos} eventos`
          : `Primer evento alterado · ${cadena.id_primer_evento_alterado}`
      }}
    </AvisoBanner>
    <p v-if="resultado && !resultado.eventos.length">Sin eventos que coincidan con los filtros.</p>
    <details v-for="evento in resultado?.eventos" :key="evento.id_evento" class="evento">
      <summary>
        {{ fecha.format(new Date(evento.fecha_evento)) }} · {{ evento.descripcion_evento }}
      </summary>
      <dl>
        <dt>Tipo</dt>
        <dd>{{ evento.tipo_evento }}</dd>
        <dt>Evento</dt>
        <dd>{{ evento.id_evento }}</dd>
        <dt>Usuario</dt>
        <dd>{{ evento.id_usuario ?? 'Sistema' }}</dd>
        <dt>Dirección IP</dt>
        <dd>{{ evento.ip_origen }}</dd>
        <dt>Hash</dt>
        <dd>{{ evento.hash_evento }}</dd>
        <template v-if="evento.datos_anteriores"
          ><dt>Datos anteriores</dt>
          <dd>{{ evento.datos_anteriores }}</dd></template
        >
        <template v-if="evento.datos_nuevos"
          ><dt>Datos nuevos</dt>
          <dd>{{ evento.datos_nuevos }}</dd></template
        >
      </dl>
      <BotonBase
        v-if="seleccionado !== evento.id_evento"
        variante="secundario"
        @click="observar(evento.id_evento)"
      >
        Añadir observación
      </BotonBase>
      <form v-else class="filtros" @submit.prevent="guardar">
        <label for="observacion">Observación de revisión</label>
        <textarea id="observacion" v-model="observacion" required maxlength="500" rows="3" />
        <BotonBase type="submit" :disabled="ocupado || !observacion.trim()"
          >Registrar observación</BotonBase
        >
      </form>
    </details>
    <div v-if="resultado" class="acciones">
      <BotonBase
        v-if="resultado.pagina > 1"
        :disabled="ocupado"
        @click="cargar(resultado.pagina - 1)"
        >Anterior</BotonBase
      >
      <BotonBase
        v-if="resultado.pagina * resultado.tamano < resultado.total"
        :disabled="ocupado"
        @click="cargar(resultado.pagina + 1)"
        >Siguiente</BotonBase
      >
    </div>
  </LayoutGestion>
</template>

<style scoped>
.filtros,
.acciones {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: end;
  margin-block: 1rem;
}
.filtros label {
  display: grid;
  gap: 0.25rem;
}
.evento {
  border-bottom: 1px solid var(--color-salvia);
  padding-block: 0.75rem;
  overflow-wrap: anywhere;
}
.evento summary {
  cursor: pointer;
}
.evento dd {
  margin-inline: 0;
}
</style>
