<script setup lang="ts">
import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useRenovacionPorActividad } from '@/composables/useRenovacionPorActividad'
import { RUTAS } from '@/router/nombres'
import { useSesionStore } from '@/stores/sesion'

const sesion = useSesionStore()
const router = useRouter()
const ruta = useRoute()

useRenovacionPorActividad()

// Si la sesión expira (30 min sin actividad o token revocado), vuelve al inicio de sesión.
watch(
  () => sesion.motivoCierre,
  (motivo) => {
    if (motivo === 'expirada' && !ruta.meta.publica && !ruta.meta.soloVisitante) {
      void router.push({ name: RUTAS.inicioSesion, query: { redirigir: ruta.fullPath } })
    }
  },
)
</script>

<template>
  <RouterView />
</template>
