<script setup lang="ts">
/** J03 Lobby: saldo regular y promocional, mesas y estado de juego responsable. */
import { Info, ShieldCheck } from 'lucide-vue-next'
import { onMounted, ref } from 'vue'

import BarraProgreso from '@/components/base/BarraProgreso.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import TarjetaJuego from '@/components/lobby/TarjetaJuego.vue'
import { RUTAS } from '@/router/nombres'
import { consultarCatalogo, type Juego } from '@/services/juegos'
import { consultarPerfil } from '@/services/usuarios'
import { useBilleteraStore } from '@/stores/billetera'
import { useSesionStore } from '@/stores/sesion'
import { formatearFichas } from '@/utils/formato'

const billetera = useBilleteraStore()
const sesion = useSesionStore()
const nombre = ref(sesion.usuario?.nombreUsuario ?? '')
const catalogo = ref<Juego[]>([])

onMounted(async () => {
  void billetera.cargar().catch(() => undefined)
  void consultarCatalogo()
    .then((juegos) => (catalogo.value = juegos))
    .catch(() => undefined)
  try {
    nombre.value = (await consultarPerfil()).nombres.split(' ')[0] ?? nombre.value
  } catch {
    // El saludo usa el alias si el perfil no responde.
  }
})

const JUEGOS = [
  {
    juego: 'tragamonedas',
    titulo: 'Tragamonedas',
    descripcion: 'Gira los rodillos y alinea tres símbolos iguales para multiplicar tu apuesta.',
    apuestaMinima: 10,
  },
  {
    juego: 'ruleta',
    titulo: 'Ruleta europea',
    descripcion: 'Apuesta a un número, un color o una docena y espera dónde se detiene la bola.',
    apuestaMinima: 20,
  },
  {
    juego: 'blackjack',
    titulo: 'Blackjack',
    descripcion: 'Suma 21 sin pasarte y vence a la banca. El blackjack natural paga 3 a 2.',
    apuestaMinima: 25,
  },
] as const
</script>

<template>
  <LayoutJugador>
    <section class="bienvenida" aria-labelledby="titulo-lobby">
      <div class="bienvenida__texto">
        <h1 id="titulo-lobby" class="bienvenida__titulo">Hola, {{ nombre }}</h1>
        <p class="bienvenida__lema">Elige una mesa y disfruta del juego con responsabilidad.</p>
        <div class="bienvenida__acciones">
          <BotonBase :to="{ name: RUTAS.billetera }">Comprar fichas</BotonBase>
        </div>
      </div>
      <div class="saldo" aria-live="polite">
        <p class="saldo__etiqueta">Saldo disponible</p>
        <p class="saldo__total cifra">
          {{ billetera.saldo ? formatearFichas(billetera.saldo.saldo_total) : '—' }}
        </p>
        <dl v-if="billetera.saldo" class="saldo__desglose">
          <div>
            <dt>Regulares</dt>
            <dd class="cifra">{{ formatearFichas(billetera.saldo.saldo_regular) }}</dd>
          </div>
          <div>
            <dt>Promocionales</dt>
            <dd class="cifra">{{ formatearFichas(billetera.saldo.saldo_promocional) }}</dd>
          </div>
        </dl>
      </div>
    </section>

    <p class="nota">
      <Info :size="18" aria-hidden="true" />
      Las fichas se compran y se canjean con dinero simulado: la plataforma no procesa pagos reales
      ni entrega premios en dinero.
    </p>

    <section class="mesas" aria-labelledby="titulo-mesas">
      <div class="mesas__cabecera">
        <h2 id="titulo-mesas" class="mesas__titulo">Juegos</h2>
      </div>
      <div class="mesas__grilla">
        <TarjetaJuego
          v-for="juego in JUEGOS"
          :key="juego.juego"
          v-bind="juego"
          :apuesta-minima="
            catalogo.find((entrada) => entrada.nombre_juego === juego.titulo)?.apuesta_minima ??
            juego.apuestaMinima
          "
          :disponible="
            juego.juego === 'tragamonedas' &&
            catalogo.some((entrada) => entrada.nombre_juego === juego.titulo && entrada.habilitado)
          "
        />
      </div>
    </section>

    <section class="responsable" aria-labelledby="titulo-responsable">
      <h2 id="titulo-responsable" class="responsable__titulo">
        <ShieldCheck :size="20" aria-hidden="true" /> Mi juego responsable hoy
      </h2>
      <BarraProgreso
        v-if="billetera.saldo"
        :valor="billetera.saldo.compras_hoy"
        :maximo="billetera.saldo.limite_compras"
        etiqueta="Compras de fichas"
        :detalle="`${billetera.saldo.compras_hoy} / ${billetera.saldo.limite_compras}`"
      />
      <p class="responsable__nota">
        El contador de compras se reinicia a las 00:00 (hora de Ecuador).
      </p>
    </section>
  </LayoutJugador>
</template>

<style scoped>
.bienvenida {
  display: grid;
  gap: var(--espacio-6);
  padding: var(--espacio-8) var(--espacio-6);
  border: 1px solid color-mix(in srgb, var(--color-tapete-claro) 60%, var(--color-borde));
  border-radius: var(--radio-lg);
  background:
    radial-gradient(110% 140% at 0% 0%, var(--color-tapete-claro) 0%, transparent 60%),
    linear-gradient(135deg, var(--color-tapete) 0%, #0a3d28 100%);
}
.bienvenida__titulo {
  font-family: var(--fuente-display);
  font-size: var(--texto-3xl);
  font-weight: 700;
}
.bienvenida__lema {
  margin-top: var(--espacio-2);
  color: color-mix(in srgb, var(--color-marfil) 78%, transparent);
}
.bienvenida__acciones {
  display: flex;
  flex-wrap: wrap;
  gap: var(--espacio-3);
  margin-top: var(--espacio-6);
}
.saldo {
  padding: var(--espacio-5) var(--espacio-6);
  border-radius: var(--radio-md);
  background: rgb(11 17 14 / 55%);
}
.saldo__etiqueta {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.saldo__total {
  margin-top: var(--espacio-1);
  color: var(--color-oro-claro);
  font-size: var(--texto-4xl);
  font-weight: 700;
  line-height: 1;
}
.saldo__desglose {
  display: flex;
  gap: var(--espacio-6);
  margin: var(--espacio-4) 0 0;
  font-size: var(--texto-sm);
}
.saldo__desglose dt {
  color: var(--color-salvia-tenue);
}
.saldo__desglose dd {
  margin: 0;
  font-weight: 600;
}
.nota {
  display: flex;
  gap: var(--espacio-3);
  margin-top: var(--espacio-6);
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.nota :deep(svg) {
  flex: none;
  color: var(--color-oro);
}
.mesas {
  margin-top: var(--espacio-10);
}
.mesas__cabecera {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--espacio-2);
  margin-bottom: var(--espacio-4);
}
.mesas__titulo,
.responsable__titulo {
  font-family: var(--fuente-display);
  font-size: var(--texto-2xl);
  font-weight: 700;
}
.mesas__detalle {
  color: var(--color-salvia-tenue);
  font-size: var(--texto-sm);
}
.mesas__grilla {
  display: grid;
  gap: var(--espacio-5);
}
.responsable {
  display: grid;
  gap: var(--espacio-4);
  margin-top: var(--espacio-10);
  padding: var(--espacio-6);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background: var(--color-mesa);
}
.responsable__titulo {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  font-family: var(--fuente-texto);
  font-size: var(--texto-lg);
}
.responsable__titulo :deep(svg) {
  color: var(--color-oro);
}
.responsable__nota {
  color: var(--color-salvia-tenue);
  font-size: var(--texto-sm);
}
@media (min-width: 48rem) {
  .bienvenida {
    grid-template-columns: 1fr auto;
    align-items: center;
    padding: var(--espacio-10);
  }
  .saldo {
    min-width: 17rem;
    text-align: right;
  }
  .saldo__desglose {
    justify-content: flex-end;
  }
  .mesas__grilla {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
</style>
