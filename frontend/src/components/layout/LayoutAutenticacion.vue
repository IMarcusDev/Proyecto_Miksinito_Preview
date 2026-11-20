<script setup lang="ts">
/** Pantallas J01, J02 y J02b: mesa ilustrada a la izquierda y formulario a la derecha. */
import { ShieldCheck } from 'lucide-vue-next'

import MarcaCasino from '@/components/marca/MarcaCasino.vue'
import IlustracionMesa from '@/components/marca/IlustracionMesa.vue'

defineProps<{ titulo: string; subtitulo?: string }>()
</script>

<template>
  <div class="auth">
    <a class="auth__saltar" href="#formulario">Saltar al formulario</a>
    <aside class="auth__mesa">
      <IlustracionMesa class="auth__ilustracion" />
      <p class="auth__lema">La emoción del casino, sin riesgo real</p>
      <p class="auth__texto">
        Juega tragamonedas, ruleta y cartas con fichas ficticias, en un entorno seguro y con
        herramientas de juego responsable.
      </p>
    </aside>

    <main id="formulario" class="auth__panel" tabindex="-1">
      <div class="auth__tarjeta">
        <RouterLink to="/" class="auth__marca" aria-label="Casino Virtual, ir al inicio">
          <MarcaCasino />
        </RouterLink>
        <h1 class="auth__titulo">{{ titulo }}</h1>
        <p v-if="subtitulo" class="auth__subtitulo">{{ subtitulo }}</p>
        <div class="auth__contenido"><slot /></div>
        <p class="auth__mayoria">
          <ShieldCheck :size="16" aria-hidden="true" />
          Plataforma exclusiva para mayores de 18 años. Las fichas son ficticias.
        </p>
      </div>
    </main>
  </div>
</template>

<style scoped>
.auth {
  display: grid;
  min-height: 100dvh;
}
.auth__saltar {
  position: absolute;
  top: var(--espacio-2);
  left: var(--espacio-2);
  z-index: 10;
  padding: var(--espacio-2) var(--espacio-4);
  border-radius: var(--radio-sm);
  background: var(--color-oro);
  color: var(--color-oro-tinta);
  font-weight: 600;
  transform: translateY(-200%);
}
.auth__saltar:focus {
  transform: none;
}

.auth__mesa {
  display: none;
}

.auth__panel {
  display: grid;
  place-items: center;
  padding: var(--espacio-6) var(--espacio-4);
  outline: none;
}
.auth__tarjeta {
  width: 100%;
  max-width: 30rem;
  padding: var(--espacio-8) var(--espacio-6);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background: var(--color-mesa);
  box-shadow: var(--sombra-elevada);
}
.auth__marca {
  display: inline-block;
  text-decoration: none;
}
.auth__titulo {
  margin-top: var(--espacio-6);
  font-size: var(--texto-2xl);
  font-weight: 700;
  letter-spacing: -0.01em;
}
.auth__subtitulo {
  margin-top: var(--espacio-2);
  color: var(--color-salvia);
}
.auth__contenido {
  margin-top: var(--espacio-6);
}
.auth__mayoria {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--espacio-2);
  margin-top: var(--espacio-6);
  padding-top: var(--espacio-4);
  border-top: 1px solid var(--color-borde);
  color: var(--color-salvia-tenue);
  font-size: var(--texto-xs);
  text-align: center;
}

@media (min-width: 64rem) {
  .auth {
    grid-template-columns: minmax(0, 0.95fr) minmax(0, 1fr);
  }
  .auth__mesa {
    position: sticky;
    top: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 100dvh;
    padding: var(--espacio-12);
    background:
      radial-gradient(70% 55% at 50% 42%, var(--color-tapete-claro) 0%, transparent 70%),
      linear-gradient(160deg, var(--color-tapete) 0%, #062418 100%);
    text-align: center;
  }
  .auth__ilustracion {
    max-width: 30rem;
  }
  .auth__lema {
    max-width: 24rem;
    margin-top: var(--espacio-10);
    font-family: var(--fuente-display);
    font-size: var(--texto-3xl);
    font-weight: 700;
    line-height: 1.15;
    color: var(--color-marfil);
    text-wrap: balance;
  }
  .auth__texto {
    max-width: 28rem;
    margin-top: var(--espacio-4);
    color: color-mix(in srgb, var(--color-marfil) 70%, transparent);
  }
  .auth__panel {
    padding: var(--espacio-12) var(--espacio-10);
  }
  .auth__tarjeta {
    padding: var(--espacio-10);
  }
}
</style>
