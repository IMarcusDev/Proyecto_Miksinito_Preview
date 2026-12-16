<script setup lang="ts">
/** J04 Billetera, comprar fichas (RF-05): paquetes, resumen, comprobante y límite diario. */
import { CircleCheck, Coins } from 'lucide-vue-next'
import { computed, onMounted, ref } from 'vue'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BarraProgreso from '@/components/base/BarraProgreso.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import HistorialBilletera from '@/components/billetera/HistorialBilletera.vue'
import LayoutJugador from '@/components/layout/LayoutJugador.vue'
import { RUTAS } from '@/router/nombres'
import { ErrorApi } from '@/services/http'
import { listarPaquetes } from '@/services/billetera'
import { useBilleteraStore } from '@/stores/billetera'
import type { Comprobante, Paquete } from '@/types/usuarios'
import { erroresDe } from '@/utils/errores'
import { formatearFichas, formatearUsd } from '@/utils/formato'

const billetera = useBilleteraStore()
const paquetes = ref<Paquete[]>([])
const seleccionado = ref<string | null>(null)
const comprando = ref(false)
const error = ref<string | null>(null)
const errorLimite = ref<string | null>(null)
const comprobante = ref<Comprobante | null>(null)
const ultimaCompra = ref<string | undefined>(undefined)

const NOMBRES: Record<number, string> = {
  500: 'Básico',
  1000: 'Estándar',
  2500: 'Preferido',
  5000: 'Máximo',
}

const paquete = computed(() => paquetes.value.find((p) => p.id_paquete === seleccionado.value))
const mensajeLimite = computed(
  () =>
    errorLimite.value ??
    (billetera.limiteAlcanzado
      ? `Alcanzaste tu límite de ${billetera.saldo?.limite_compras} compras diarias. Podrás volver a comprar a las 00:00 (hora de Ecuador).`
      : null),
)

onMounted(async () => {
  try {
    const [lista] = await Promise.all([listarPaquetes(), billetera.cargar()])
    paquetes.value = lista
    seleccionado.value =
      lista.find((p) => p.cantidad_fichas === 2500)?.id_paquete ?? lista[0]?.id_paquete ?? null
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
  }
})

async function confirmar(): Promise<void> {
  if (!seleccionado.value) return
  error.value = null
  comprando.value = true
  try {
    comprobante.value = await billetera.comprar(seleccionado.value)
    ultimaCompra.value = comprobante.value.id_transaccion
  } catch (fallo) {
    if (fallo instanceof ErrorApi && fallo.regla === 'RN-09') {
      errorLimite.value = fallo.mensaje
      void billetera.cargar()
    } else {
      error.value = erroresDe(fallo, {}).general
    }
  } finally {
    comprando.value = false
  }
}

function seleccionarConTeclado(evento: KeyboardEvent, indice: number): void {
  const delta = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[evento.key]
  if (!delta) return
  evento.preventDefault()
  const siguiente = paquetes.value[(indice + delta + paquetes.value.length) % paquetes.value.length]
  if (siguiente) {
    seleccionado.value = siguiente.id_paquete
    ;(document.getElementById(`paquete-${siguiente.id_paquete}`) as HTMLElement | null)?.focus()
  }
}
</script>

<template>
  <LayoutJugador>
    <header class="encabezado">
      <h1 class="encabezado__titulo">Billetera</h1>
      <p class="encabezado__texto">Compra fichas con dinero simulado.</p>
      <RouterLink :to="{ name: RUTAS.canje }">Canjear fichas regulares</RouterLink>
    </header>

    <AvisoBanner class="bloque">
      Valor de referencia: 1 ficha = USD 0,10 simulados. No se procesan pagos reales.
    </AvisoBanner>
    <AvisoBanner v-if="error" tono="peligro" class="bloque">{{ error }}</AvisoBanner>
    <RouterLink v-if="mensajeLimite" :to="{ name: RUTAS.limiteAlcanzado }"
      >Ver saldo y canje</RouterLink
    >

    <div class="billetera">
      <section aria-labelledby="titulo-paquetes">
        <h2 id="titulo-paquetes" class="billetera__subtitulo">Paquetes de fichas</h2>
        <div class="paquetes" role="radiogroup" aria-labelledby="titulo-paquetes">
          <button
            v-for="(p, indice) in paquetes"
            :id="`paquete-${p.id_paquete}`"
            :key="p.id_paquete"
            type="button"
            role="radio"
            class="paquete"
            :class="{ 'paquete--elegido': p.id_paquete === seleccionado }"
            :aria-checked="p.id_paquete === seleccionado"
            :tabindex="p.id_paquete === seleccionado ? 0 : -1"
            @click="seleccionado = p.id_paquete"
            @keydown="seleccionarConTeclado($event, indice)"
          >
            <span class="paquete__cabecera">
              <Coins :size="20" aria-hidden="true" />
              <span class="paquete__nombre">{{ NOMBRES[p.cantidad_fichas] ?? 'Paquete' }}</span>
            </span>
            <span class="paquete__cantidad cifra">{{ formatearFichas(p.cantidad_fichas) }}</span>
            <span class="paquete__unidad">fichas</span>
            <span class="paquete__precio">{{ formatearUsd(p.precio_simulado) }} simulados</span>
          </button>
        </div>
      </section>

      <aside class="resumen" aria-labelledby="titulo-resumen">
        <template v-if="comprobante">
          <p class="resumen__ok"><CircleCheck :size="22" aria-hidden="true" /> Compra registrada</p>
          <dl class="resumen__filas">
            <div>
              <dt>Fichas acreditadas</dt>
              <dd class="cifra">+ {{ formatearFichas(comprobante.cantidad_fichas) }}</dd>
            </div>
            <div>
              <dt>Monto simulado</dt>
              <dd class="cifra">{{ formatearUsd(comprobante.valor_simulado) }}</dd>
            </div>
            <div>
              <dt>Saldo regular</dt>
              <dd class="cifra">{{ formatearFichas(comprobante.saldo.saldo_regular) }}</dd>
            </div>
            <div>
              <dt>Comprobante</dt>
              <dd class="cifra resumen__id">
                {{ comprobante.id_transaccion.slice(0, 8).toUpperCase() }}
              </dd>
            </div>
          </dl>
          <BotonBase variante="secundario" bloque @click="comprobante = null"
            >Hacer otra compra</BotonBase
          >
        </template>

        <template v-else>
          <h2 id="titulo-resumen" class="resumen__titulo">Resumen</h2>
          <dl v-if="billetera.saldo" class="resumen__filas">
            <div>
              <dt>Saldo actual</dt>
              <dd class="cifra">{{ formatearFichas(billetera.saldo.saldo_total) }} fichas</dd>
            </div>
            <div v-if="paquete">
              <dt>Compra seleccionada</dt>
              <dd class="cifra">+ {{ formatearFichas(paquete.cantidad_fichas) }} fichas</dd>
            </div>
            <div v-if="paquete">
              <dt>Monto (dinero simulado)</dt>
              <dd class="cifra">{{ formatearUsd(paquete.precio_simulado) }}</dd>
            </div>
          </dl>
          <BarraProgreso
            v-if="billetera.saldo"
            :valor="billetera.saldo.compras_hoy"
            :maximo="billetera.saldo.limite_compras"
            etiqueta="Compras usadas hoy"
            :detalle="`${billetera.saldo.compras_hoy} / ${billetera.saldo.limite_compras}`"
          />
          <AvisoBanner
            v-if="mensajeLimite"
            tono="advertencia"
            titulo="Límite diario alcanzado (RN-09)"
          >
            {{ mensajeLimite }}
          </AvisoBanner>
          <BotonBase
            tamano="lg"
            bloque
            :cargando="comprando"
            :deshabilitado="!paquete || Boolean(mensajeLimite)"
            @click="confirmar"
          >
            Confirmar compra
          </BotonBase>
          <p class="resumen__nota">
            El saldo final lo calcula el servidor. El límite de compras diarias podrás ajustarlo
            entre 1 y 5 en Juego responsable.
          </p>
        </template>
      </aside>
    </div>
    <HistorialBilletera :ultima-compra="ultimaCompra" class="bloque" />
  </LayoutJugador>
</template>

<style scoped>
.encabezado__titulo {
  font-family: var(--fuente-display);
  font-size: var(--texto-3xl);
  font-weight: 700;
}
.encabezado__texto {
  margin-top: var(--espacio-1);
  color: var(--color-salvia);
}
.bloque {
  margin-top: var(--espacio-5);
}
.billetera {
  display: grid;
  gap: var(--espacio-6);
  margin-top: var(--espacio-6);
}
.billetera__subtitulo {
  margin-bottom: var(--espacio-4);
  font-size: var(--texto-lg);
  font-weight: 600;
}
.paquetes {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--espacio-4);
}
.paquete {
  display: grid;
  justify-items: start;
  gap: var(--espacio-1);
  padding: var(--espacio-5);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background: var(--color-mesa);
  color: var(--color-marfil);
  text-align: left;
  cursor: pointer;
  transition:
    border-color var(--duracion-rapida) var(--curva),
    background-color var(--duracion-rapida) var(--curva);
}
.paquete:hover {
  border-color: var(--color-borde-fuerte);
}
.paquete:focus-visible {
  border-radius: var(--radio-lg);
}
.paquete--elegido {
  border-color: var(--color-oro);
  background: color-mix(in srgb, var(--color-oro) 8%, var(--color-mesa));
}
.paquete__cabecera {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  margin-bottom: var(--espacio-3);
  color: var(--color-oro);
}
.paquete__nombre {
  color: var(--color-salvia);
  font-size: var(--texto-xs);
  font-weight: 600;
}
.paquete--elegido .paquete__nombre {
  color: var(--color-oro-claro);
}
.paquete__cantidad {
  font-size: var(--texto-3xl);
  font-weight: 700;
  line-height: 1;
}
.paquete--elegido .paquete__cantidad {
  color: var(--color-oro-claro);
}
.paquete__unidad {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.paquete__precio {
  margin-top: var(--espacio-3);
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.resumen {
  display: grid;
  align-content: start;
  gap: var(--espacio-5);
  padding: var(--espacio-6);
  border: 1px solid var(--color-borde);
  border-radius: var(--radio-lg);
  background: var(--color-mesa);
}
.resumen__titulo {
  font-family: var(--fuente-display);
  font-size: var(--texto-xl);
  font-weight: 700;
}
.resumen__filas {
  display: grid;
  gap: var(--espacio-3);
  margin: 0;
}
.resumen__filas div {
  display: flex;
  justify-content: space-between;
  gap: var(--espacio-4);
  font-size: var(--texto-sm);
}
.resumen__filas dt {
  color: var(--color-salvia);
}
.resumen__filas dd {
  margin: 0;
  font-weight: 600;
}
.resumen__id {
  letter-spacing: 0.06em;
}
.resumen__ok {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  color: var(--color-exito);
  font-size: var(--texto-lg);
  font-weight: 600;
}
.resumen__nota {
  color: var(--color-salvia-tenue);
  font-size: var(--texto-xs);
}
@media (min-width: 36rem) {
  .paquetes {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (min-width: 64rem) {
  .billetera {
    grid-template-columns: minmax(0, 1fr) 22rem;
  }
  .resumen {
    position: sticky;
    top: 6rem;
  }
}
</style>
