<script setup lang="ts">
/** Estructura de las pantallas del jugador (J03, J04...): navegación, saldo y cuenta. */
import { ChevronDown, Coins, LogOut } from 'lucide-vue-next'
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import MarcaCasino from '@/components/marca/MarcaCasino.vue'
import { RUTAS } from '@/router/nombres'
import { useBilleteraStore } from '@/stores/billetera'
import { useSesionStore } from '@/stores/sesion'
import { formatearFichas, iniciales } from '@/utils/formato'

const sesion = useSesionStore()
const billetera = useBilleteraStore()
const router = useRouter()
const menuAbierto = ref(false)

const ENLACES = [
  { nombre: RUTAS.lobby, texto: 'Lobby' },
  { nombre: RUTAS.billetera, texto: 'Billetera' },
]

const alias = computed(() => sesion.usuario?.nombreUsuario ?? '')

onMounted(() => {
  if (!billetera.saldo) void billetera.cargar().catch(() => undefined)
})

async function salir(): Promise<void> {
  menuAbierto.value = false
  await sesion.salir()
  billetera.limpiar()
  await router.push({ name: RUTAS.inicioSesion })
}
</script>

<template>
  <div class="jugador">
    <a class="jugador__saltar" href="#contenido">Saltar al contenido</a>
    <header class="jugador__cabecera">
      <div class="jugador__barra">
        <RouterLink :to="{ name: RUTAS.lobby }" class="jugador__marca" aria-label="Ir al lobby">
          <MarcaCasino compacta />
        </RouterLink>

        <nav class="jugador__nav" aria-label="Principal">
          <RouterLink
            v-for="enlace in ENLACES"
            :key="enlace.nombre"
            :to="{ name: enlace.nombre }"
            class="jugador__enlace"
            active-class="jugador__enlace--activo"
          >
            {{ enlace.texto }}
          </RouterLink>
        </nav>

        <RouterLink
          v-if="billetera.saldo"
          :to="{ name: RUTAS.billetera }"
          class="jugador__saldo cifra"
          :aria-label="`Saldo: ${formatearFichas(billetera.saldo.saldo_total)} fichas`"
        >
          <Coins :size="16" aria-hidden="true" />
          {{ formatearFichas(billetera.saldo.saldo_total) }}
          <span class="jugador__saldo-unidad">fichas</span>
        </RouterLink>

        <div class="jugador__cuenta">
          <button
            type="button"
            class="jugador__avatar-boton"
            :aria-expanded="menuAbierto"
            aria-controls="menu-cuenta"
            @click="menuAbierto = !menuAbierto"
          >
            <span class="jugador__avatar" aria-hidden="true">{{ iniciales(alias) }}</span>
            <span class="jugador__alias">{{ alias }}</span>
            <ChevronDown class="jugador__flecha" :size="16" aria-hidden="true" />
          </button>
          <div v-if="menuAbierto" id="menu-cuenta" class="jugador__menu">
            <p class="jugador__menu-rol">Jugador</p>
            <RouterLink :to="{ name: RUTAS.juegoResponsable }" class="jugador__menu-item">
              Juego responsable
            </RouterLink>
            <button type="button" class="jugador__menu-item" @click="salir">
              <LogOut :size="16" aria-hidden="true" /> Cerrar sesión
            </button>
          </div>
        </div>
      </div>
    </header>

    <main id="contenido" class="jugador__contenido" tabindex="-1">
      <slot />
    </main>

    <footer class="jugador__pie">
      Fichas ficticias con dinero simulado: no hay pagos reales ni premios en dinero. Juega con
      responsabilidad.
    </footer>
  </div>
</template>

<style scoped>
.jugador {
  display: grid;
  grid-template-rows: auto 1fr auto;
  min-height: 100dvh;
}
.jugador__saltar {
  position: absolute;
  top: var(--espacio-2);
  left: var(--espacio-2);
  z-index: 20;
  padding: var(--espacio-2) var(--espacio-4);
  border-radius: var(--radio-sm);
  background: var(--color-oro);
  color: var(--color-oro-tinta);
  font-weight: 600;
  transform: translateY(-200%);
}
.jugador__saltar:focus {
  transform: none;
}

.jugador__cabecera {
  position: sticky;
  top: 0;
  z-index: 10;
  border-bottom: 1px solid var(--color-borde);
  background: color-mix(in srgb, var(--color-fieltro) 88%, transparent);
  backdrop-filter: blur(10px);
}
.jugador__barra {
  display: grid;
  grid-template-columns: auto 1fr auto auto;
  grid-template-areas:
    'marca . saldo cuenta'
    'nav nav nav nav';
  align-items: center;
  gap: var(--espacio-3) var(--espacio-2);
  max-width: var(--ancho-contenido);
  margin: 0 auto;
  padding: var(--espacio-3) var(--espacio-4) 0;
}
.jugador__marca {
  grid-area: marca;
  text-decoration: none;
}
.jugador__nav {
  grid-area: nav;
  display: flex;
  gap: var(--espacio-6);
  overflow-x: auto;
}
.jugador__enlace {
  position: relative;
  padding: var(--espacio-3) 0;
  color: var(--color-salvia);
  font-weight: 500;
  text-decoration: none;
  white-space: nowrap;
}
.jugador__enlace:hover {
  color: var(--color-marfil);
}
.jugador__enlace--activo {
  color: var(--color-oro-claro);
}
.jugador__enlace--activo::after {
  content: '';
  position: absolute;
  inset: auto 0 -1px;
  height: 2px;
  border-radius: 2px;
  background: var(--color-oro);
}
.jugador__saldo {
  grid-area: saldo;
  display: inline-flex;
  align-items: center;
  gap: var(--espacio-2);
  padding: 0.4rem 0.85rem;
  border: 1px solid color-mix(in srgb, var(--color-oro) 55%, transparent);
  border-radius: var(--radio-pildora);
  color: var(--color-oro-claro);
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
}
.jugador__saldo-unidad {
  display: none;
}
.jugador__cuenta {
  grid-area: cuenta;
  position: relative;
}
.jugador__avatar-boton {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  padding: 0.2rem;
  border: 0;
  border-radius: var(--radio-pildora);
  background: none;
  color: var(--color-salvia);
  cursor: pointer;
}
.jugador__avatar {
  display: grid;
  place-items: center;
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 50%;
  background: var(--color-pano);
  color: var(--color-oro-claro);
  font-size: var(--texto-sm);
  font-weight: 700;
}
.jugador__flecha {
  display: none;
}
.jugador__alias {
  display: none;
  color: var(--color-marfil);
  font-weight: 500;
}
.jugador__menu {
  position: absolute;
  top: calc(100% + var(--espacio-2));
  right: 0;
  min-width: 12rem;
  padding: var(--espacio-2);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-md);
  background: var(--color-mesa);
  box-shadow: var(--sombra-elevada);
}
.jugador__menu-rol {
  padding: var(--espacio-2) var(--espacio-3);
  color: var(--color-salvia-tenue);
  font-size: var(--texto-xs);
}
.jugador__menu-item {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  width: 100%;
  padding: var(--espacio-2) var(--espacio-3);
  border: 0;
  border-radius: var(--radio-sm);
  background: none;
  color: var(--color-marfil);
  cursor: pointer;
  text-align: left;
}
.jugador__menu-item:hover {
  background: var(--color-pano);
}

.jugador__contenido {
  width: 100%;
  max-width: var(--ancho-contenido);
  margin: 0 auto;
  padding: var(--espacio-6) var(--espacio-4) var(--espacio-12);
  outline: none;
}
.jugador__pie {
  max-width: var(--ancho-contenido);
  margin: 0 auto;
  padding: var(--espacio-6) var(--espacio-4) var(--espacio-8);
  color: var(--color-salvia-tenue);
  font-size: var(--texto-xs);
  text-align: center;
}

@media (min-width: 48rem) {
  .jugador__barra {
    grid-template-columns: auto 1fr auto auto;
    grid-template-areas: 'marca nav saldo cuenta';
    padding: var(--espacio-3) var(--espacio-8);
  }
  .jugador__nav {
    margin-left: var(--espacio-8);
  }
  .jugador__enlace {
    padding: var(--espacio-4) 0;
  }
  .jugador__saldo-unidad,
  .jugador__alias,
  .jugador__flecha {
    display: inline;
  }
  .jugador__barra {
    column-gap: var(--espacio-4);
  }
  .jugador__contenido {
    padding: var(--espacio-8) var(--espacio-8) var(--espacio-16);
  }
}
</style>
