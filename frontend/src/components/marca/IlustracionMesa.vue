<script setup lang="ts">
/**
 * Ruleta europea (0 verde y 36 números en el orden real del cilindro) con un as de picas y
 * un rey de corazones. Decorativa: oculta a lectores de pantalla. La rueda da un solo giro
 * lento al cargar (se omite con movimiento reducido).
 */
const ORDEN = [
  0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14,
  31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
]
const ROJOS = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36])
const ANGULO = 360 / ORDEN.length

function sector(indice: number): string {
  const a = ((indice * ANGULO - 90 - ANGULO / 2) * Math.PI) / 180
  const b = (((indice + 1) * ANGULO - 90 - ANGULO / 2) * Math.PI) / 180
  const [r1, r2] = [92, 150]
  const p = (r: number, t: number) =>
    `${(160 + r * Math.cos(t)).toFixed(2)} ${(160 + r * Math.sin(t)).toFixed(2)}`
  return `M ${p(r2, a)} A ${r2} ${r2} 0 0 1 ${p(r2, b)} L ${p(r1, b)} A ${r1} ${r1} 0 0 0 ${p(r1, a)} Z`
}

const sectores = ORDEN.map((numero, indice) => ({
  numero,
  d: sector(indice),
  color: numero === 0 ? '#177349' : ROJOS.has(numero) ? '#b3202a' : '#161616',
}))
</script>

<template>
  <svg class="mesa" viewBox="0 0 420 340" aria-hidden="true" focusable="false">
    <defs>
      <radialGradient id="mesa-brillo" cx="50%" cy="45%" r="55%">
        <stop offset="0%" stop-color="#f0d27a" stop-opacity="0.18" />
        <stop offset="100%" stop-color="#f0d27a" stop-opacity="0" />
      </radialGradient>
    </defs>
    <ellipse cx="210" cy="300" rx="170" ry="16" fill="#000" opacity="0.28" />
    <g transform="translate(50 0)">
      <circle cx="160" cy="160" r="158" fill="url(#mesa-brillo)" />
      <circle cx="160" cy="160" r="156" fill="#d4af37" />
      <g class="mesa__rueda">
        <path
          v-for="s in sectores"
          :key="s.numero"
          :d="s.d"
          :fill="s.color"
          stroke="#0b110e"
          stroke-width="0.8"
        />
        <circle cx="160" cy="160" r="92" fill="#141e19" stroke="#d4af37" stroke-width="2" />
        <circle cx="160" cy="160" r="62" fill="none" stroke="#2a3c33" stroke-width="1" />
        <circle cx="198" cy="40" r="6.5" fill="#fbf8f0" />
      </g>
      <circle cx="160" cy="160" r="22" fill="#f0d27a" />
      <circle cx="160" cy="160" r="8" fill="#d4af37" />
    </g>
    <g transform="translate(18 150) rotate(-14)">
      <rect width="104" height="146" rx="10" fill="#fbf8f0" />
      <rect x="0.5" y="0.5" width="103" height="145" rx="9.5" fill="none" stroke="#e8e2d0" />
      <text
        x="12"
        y="30"
        font-family="Cinzel, serif"
        font-size="22"
        font-weight="700"
        fill="#161616"
      >
        A
      </text>
      <path
        d="M52 52c-9 11-24 18-24 31 0 7 6 12 12 12 4 0 7-2 9-4-1 6-3 10-6 13h18c-3-3-5-7-6-13 2 2 5 4 9 4 6 0 12-5 12-12 0-13-15-20-24-31z"
        fill="#161616"
      />
    </g>
    <g transform="translate(300 140) rotate(12)">
      <rect width="104" height="146" rx="10" fill="#fbf8f0" />
      <rect x="0.5" y="0.5" width="103" height="145" rx="9.5" fill="none" stroke="#e8e2d0" />
      <text
        x="12"
        y="30"
        font-family="Cinzel, serif"
        font-size="22"
        font-weight="700"
        fill="#b3202a"
      >
        K
      </text>
      <path
        d="M52 100c-15-11-26-20-26-33 0-8 6-14 13-14 6 0 10 3 13 8 3-5 7-8 13-8 7 0 13 6 13 14 0 13-11 22-26 33z"
        fill="#b3202a"
      />
    </g>
  </svg>
</template>

<style scoped>
.mesa {
  display: block;
  width: 100%;
  height: auto;
  filter: drop-shadow(0 24px 40px rgb(0 0 0 / 45%));
}
.mesa__rueda {
  transform-origin: 160px 160px;
  animation: girar-rueda 2.8s cubic-bezier(0.15, 0.6, 0.2, 1) both;
}
@keyframes girar-rueda {
  from {
    transform: rotate(-200deg);
  }
}
</style>
