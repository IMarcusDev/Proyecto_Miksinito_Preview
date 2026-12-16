<script setup lang="ts">
/**
 * Inicio provisional del administrador y del auditor (acceso con segundo factor ya disponible).
 * En la Iteración 4 lo reemplazan A01 Estadísticas y A04 Auditoría.
 */
import { LogOut, ShieldCheck } from 'lucide-vue-next'
import { computed } from 'vue'
import { useRouter } from 'vue-router'

import BotonBase from '@/components/base/BotonBase.vue'
import LayoutPublico from '@/components/layout/LayoutPublico.vue'
import { RUTAS } from '@/router/nombres'
import { useSesionStore } from '@/stores/sesion'

const sesion = useSesionStore()
const router = useRouter()

const rol = computed(() =>
  sesion.rol === 'auditor_cumplimiento' ? 'Auditor de cumplimiento' : 'Administrador',
)
const herramientas = computed(() =>
  sesion.rol === 'auditor_cumplimiento'
    ? 'la bitácora de auditoría con filtros, la exportación a CSV y PDF y la verificación de la cadena'
    : 'la gestión de jugadores, la configuración de juegos y las estadísticas',
)

async function salir(): Promise<void> {
  await sesion.salir()
  await router.push({ name: RUTAS.inicioSesion })
}
</script>

<template>
  <LayoutPublico>
    <section class="panel" aria-labelledby="titulo-panel">
      <p class="panel__rol">
        <ShieldCheck :size="18" aria-hidden="true" /> {{ rol }}. Segundo factor verificado.
      </p>
      <h1 id="titulo-panel" class="panel__titulo">Hola, {{ sesion.usuario?.nombreUsuario }}</h1>
      <p class="panel__texto">
        Tu acceso está listo. Desde aquí podrás usar {{ herramientas }} cuando se habiliten en la
        próxima versión.
      </p>
      <BotonBase variante="secundario" @click="salir">
        <template #icono><LogOut :size="16" aria-hidden="true" /></template>
        Cerrar sesión
      </BotonBase>
    </section>
  </LayoutPublico>
</template>

<style scoped>
.panel {
  display: grid;
  justify-items: start;
  gap: var(--espacio-4);
  max-width: 38rem;
  padding-block: var(--espacio-10);
}
.panel__rol {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  color: var(--color-oro-claro);
  font-size: var(--texto-sm);
  font-weight: 600;
}
.panel__titulo {
  font-family: var(--fuente-display);
  font-size: var(--texto-3xl);
  font-weight: 700;
}
.panel__texto {
  color: var(--color-salvia);
  font-size: var(--texto-lg);
}
</style>
