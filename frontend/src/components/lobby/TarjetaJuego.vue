<script setup lang="ts">
import BotonBase from '@/components/base/BotonBase.vue'
import InsigniaEstado from '@/components/base/InsigniaEstado.vue'
import { RUTAS } from '@/router/nombres'

defineProps<{
  juego: 'tragamonedas' | 'ruleta' | 'blackjack'
  titulo: string
  descripcion: string
  apuestaMinima: number
  disponible: boolean
}>()
</script>

<template>
  <article class="juego" :aria-labelledby="`juego-${juego}`">
    <div class="juego__escena" aria-hidden="true">
      <svg v-if="juego === 'tragamonedas'" viewBox="0 0 220 110">
        <rect
          x="8"
          y="12"
          width="204"
          height="86"
          rx="14"
          fill="#b3202a"
          stroke="#d4af37"
          stroke-width="4"
        />
        <g
          font-family="Cinzel, serif"
          font-size="44"
          font-weight="700"
          fill="#b3202a"
          text-anchor="middle"
        >
          <rect x="24" y="24" width="52" height="62" rx="8" fill="#fbf8f0" />
          <text x="50" y="72">7</text>
          <rect x="84" y="24" width="52" height="62" rx="8" fill="#fbf8f0" />
          <text x="110" y="72">7</text>
          <rect x="144" y="24" width="52" height="62" rx="8" fill="#fbf8f0" />
          <text x="170" y="72">7</text>
        </g>
      </svg>
      <svg v-else-if="juego === 'ruleta'" viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="56" fill="#d4af37" />
        <circle
          cx="60"
          cy="60"
          r="50"
          fill="none"
          stroke="#161616"
          stroke-width="16"
          stroke-dasharray="8.3 8.3"
        />
        <circle
          cx="60"
          cy="60"
          r="50"
          fill="none"
          stroke="#b3202a"
          stroke-width="16"
          stroke-dasharray="8.3 8.3"
          stroke-dashoffset="8.3"
        />
        <circle cx="60" cy="60" r="34" fill="#141e19" stroke="#d4af37" stroke-width="1.5" />
        <circle cx="60" cy="60" r="10" fill="#f0d27a" />
        <circle cx="80" cy="18" r="4" fill="#fbf8f0" />
      </svg>
      <svg v-else viewBox="0 0 170 120">
        <g transform="translate(22 14) rotate(-8)">
          <rect width="70" height="96" rx="8" fill="#fbf8f0" />
          <text
            x="9"
            y="22"
            font-family="Cinzel, serif"
            font-size="17"
            font-weight="700"
            fill="#161616"
          >
            A
          </text>
          <path
            d="M35 36c-6 7-16 12-16 21 0 5 4 8 8 8 3 0 5-1 6-3-1 4-2 7-4 9h12c-2-2-3-5-4-9 1 2 3 3 6 3 4 0 8-3 8-8 0-9-10-14-16-21z"
            fill="#161616"
          />
        </g>
        <g transform="translate(78 12) rotate(9)">
          <rect width="70" height="96" rx="8" fill="#fbf8f0" />
          <text
            x="9"
            y="22"
            font-family="Cinzel, serif"
            font-size="17"
            font-weight="700"
            fill="#b3202a"
          >
            K
          </text>
          <path
            d="M35 70c-10-7-17-13-17-22 0-5 4-9 9-9 4 0 6 2 8 5 2-3 4-5 8-5 5 0 9 4 9 9 0 9-7 15-17 22z"
            fill="#b3202a"
          />
        </g>
      </svg>
    </div>
    <div class="juego__cuerpo">
      <div class="juego__cabecera">
        <h3 :id="`juego-${juego}`" class="juego__titulo">{{ titulo }}</h3>
        <InsigniaEstado v-if="!disponible" :punto="false">Próximamente</InsigniaEstado>
      </div>
      <p class="juego__descripcion">{{ descripcion }}</p>
      <p class="juego__minima">
        Apuesta mínima: <span class="cifra">{{ apuestaMinima }}</span> fichas
      </p>
      <BotonBase v-if="disponible && juego === 'tragamonedas'" :to="{ name: RUTAS.tragamonedas }">
        Jugar tragamonedas
      </BotonBase>
    </div>
  </article>
</template>

<style scoped>
.juego {
  display: grid;
  grid-template-rows: auto 1fr;
  overflow: hidden;
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background: var(--color-mesa);
}
.juego__escena {
  display: grid;
  place-items: center;
  height: 10.5rem;
  padding: var(--espacio-5);
  background: radial-gradient(
    80% 90% at 50% 40%,
    var(--color-tapete-claro),
    var(--color-tapete) 70%
  );
}
.juego__escena svg {
  height: 100%;
  max-width: 100%;
  filter: drop-shadow(0 10px 16px rgb(0 0 0 / 35%));
}
.juego__cuerpo {
  display: grid;
  align-content: start;
  gap: var(--espacio-2);
  padding: var(--espacio-5);
}
.juego__cabecera {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--espacio-3);
}
.juego__titulo {
  font-family: var(--fuente-display);
  font-size: var(--texto-xl);
  font-weight: 700;
}
.juego__descripcion {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.juego__minima {
  margin-top: var(--espacio-2);
  color: var(--color-oro-claro);
  font-size: var(--texto-sm);
  font-weight: 500;
}
</style>
