<script setup lang="ts">
import { useRouter } from 'vue-router'

import BotonBase from '@/components/base/BotonBase.vue'
import LayoutPublico from '@/components/layout/LayoutPublico.vue'
import { RUTAS } from '@/router/nombres'
import { useSesionStore } from '@/stores/sesion'

const sesion = useSesionStore()
const router = useRouter()

async function salir(): Promise<void> {
  await sesion.salir()
  await router.push({ name: RUTAS.inicioSesion })
}
</script>

<template>
  <LayoutPublico>
    <nav class="gestion-nav" aria-label="Panel de gestión">
      <RouterLink :to="{ name: RUTAS.adminEstadisticas }">Estadísticas</RouterLink>
      <template v-if="sesion.rol === 'administrador'">
        <RouterLink :to="{ name: RUTAS.adminUsuarios }">Jugadores</RouterLink>
        <RouterLink :to="{ name: RUTAS.adminJuegos }">Juegos</RouterLink>
      </template>
      <RouterLink v-else :to="{ name: RUTAS.adminAuditoria }">Auditoría</RouterLink>
      <BotonBase variante="secundario" @click="salir">Cerrar sesión</BotonBase>
    </nav>
    <slot />
  </LayoutPublico>
</template>

<style scoped>
.gestion-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  align-items: center;
  margin-block: 1rem 2rem;
}
.router-link-exact-active {
  font-weight: 700;
}
</style>
