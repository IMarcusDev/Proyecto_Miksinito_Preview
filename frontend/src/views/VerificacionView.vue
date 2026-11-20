<script setup lang="ts">
/** J02b Verificación de cuenta: código de 6 dígitos, 15 minutos y 5 intentos (RF-03, RN-04). */
import { CircleCheck, Clock3, Gift } from 'lucide-vue-next'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import CampoTexto from '@/components/base/CampoTexto.vue'
import EntradaCodigo from '@/components/base/EntradaCodigo.vue'
import LayoutAutenticacion from '@/components/layout/LayoutAutenticacion.vue'
import { RUTAS } from '@/router/nombres'
import { activar, reenviarCodigo } from '@/services/usuarios'
import { erroresDe } from '@/utils/errores'

const VIGENCIA_S = 15 * 60
const ESPERA_REENVIO_S = 30

const ruta = useRoute()
const router = useRouter()

const correo = ref(typeof ruta.query.correo === 'string' ? ruta.query.correo : '')
const pendienteIdentidad = ruta.query.estado === 'pendiente_verificacion'
const codigo = ref('')
const restante = ref(VIGENCIA_S)
const esperaReenvio = ref(0)
const cargando = ref(false)
const error = ref<string | null>(null)
const aviso = ref<string | null>(null)
const activada = ref<{ saldo: number; bono: boolean } | null>(null)
let reloj: ReturnType<typeof setInterval> | undefined

const tiempo = computed(() => {
  const minutos = Math.floor(restante.value / 60)
  return `${minutos}:${String(restante.value % 60).padStart(2, '0')}`
})

onMounted(() => {
  reloj = setInterval(() => {
    restante.value = Math.max(0, restante.value - 1)
    esperaReenvio.value = Math.max(0, esperaReenvio.value - 1)
  }, 1000)
})
onBeforeUnmount(() => clearInterval(reloj))

async function activarCuenta(): Promise<void> {
  error.value = null
  if (codigo.value.length !== 6) {
    error.value = 'Ingresa los 6 dígitos del código.'
    return
  }
  cargando.value = true
  try {
    const resultado = await activar(correo.value.trim(), codigo.value)
    activada.value = { saldo: resultado.saldo_promocional, bono: resultado.bono_acreditado }
  } catch (fallo) {
    error.value = erroresDe(fallo, {}).general
    codigo.value = ''
  } finally {
    cargando.value = false
  }
}

async function reenviar(): Promise<void> {
  error.value = null
  await reenviarCodigo(correo.value.trim())
  aviso.value = `Si tu cuenta está pendiente, enviamos un código nuevo a ${correo.value}.`
  restante.value = VIGENCIA_S
  esperaReenvio.value = ESPERA_REENVIO_S
  codigo.value = ''
}

function irAIniciarSesion(): void {
  void router.push({ name: RUTAS.inicioSesion, query: { correo: correo.value } })
}
</script>

<template>
  <LayoutAutenticacion v-if="activada" titulo="Cuenta activa" subtitulo="Ya puedes iniciar sesión.">
    <div class="listo">
      <p class="listo__bono">
        <Gift :size="22" aria-hidden="true" />
        <span v-if="activada.bono">
          Recibiste <strong class="cifra">{{ activada.saldo }}</strong> fichas promocionales de
          bienvenida.
        </span>
        <span v-else
          >Tu cuenta está activa. Esta cédula ya había recibido el bono de bienvenida.</span
        >
      </p>
      <p class="listo__nota">
        Las fichas promocionales solo sirven para apostar y se usan antes que las regulares; no se
        pueden canjear.
      </p>
      <BotonBase tamano="lg" bloque @click="irAIniciarSesion">Iniciar sesión</BotonBase>
    </div>
  </LayoutAutenticacion>

  <LayoutAutenticacion
    v-else
    titulo="Verifica tu cuenta"
    :subtitulo="
      correo
        ? `Enviamos un código de 6 dígitos a ${correo}.`
        : 'Ingresa tu correo y el código que te enviamos.'
    "
  >
    <ul class="pasos" aria-label="Estado de la verificación">
      <li class="pasos__item pasos__item--hecho">
        <CircleCheck :size="18" aria-hidden="true" /> Cédula válida
      </li>
      <li class="pasos__item pasos__item--hecho">
        <CircleCheck :size="18" aria-hidden="true" /> Mayor de 18 años
      </li>
      <li
        class="pasos__item"
        :class="pendienteIdentidad ? 'pasos__item--pendiente' : 'pasos__item--hecho'"
      >
        <Clock3 v-if="pendienteIdentidad" :size="18" aria-hidden="true" />
        <CircleCheck v-else :size="18" aria-hidden="true" />
        {{ pendienteIdentidad ? 'Identidad en verificación' : 'Identidad confirmada' }}
      </li>
      <li class="pasos__item pasos__item--pendiente">
        <Clock3 :size="18" aria-hidden="true" /> Correo pendiente de confirmación
      </li>
    </ul>

    <AvisoBanner v-if="pendienteIdentidad" tono="advertencia" class="verificacion__aviso">
      El servicio de identidad no respondió a tiempo. Reintentaremos en segundo plano y te
      enviaremos el código en cuanto confirme tus datos.
    </AvisoBanner>
    <AvisoBanner v-if="error" tono="peligro" class="verificacion__aviso">{{ error }}</AvisoBanner>
    <AvisoBanner v-else-if="aviso" class="verificacion__aviso">{{ aviso }}</AvisoBanner>

    <form class="verificacion" novalidate @submit.prevent="activarCuenta">
      <CampoTexto
        v-if="!ruta.query.correo"
        v-model="correo"
        etiqueta="Correo electrónico"
        tipo="email"
        requerido
      />
      <EntradaCodigo
        v-model="codigo"
        etiqueta="Código de verificación"
        :invalido="Boolean(error)"
        @completo="activarCuenta"
      />
      <div class="verificacion__tiempo">
        <span v-if="restante > 0" class="cifra" aria-live="off"
          >El código vence en {{ tiempo }}</span
        >
        <span v-else class="verificacion__vencido">El código venció: pide uno nuevo.</span>
        <BotonBase
          variante="fantasma"
          tamano="sm"
          :deshabilitado="esperaReenvio > 0 || !correo"
          @click="reenviar"
        >
          {{ esperaReenvio > 0 ? `Reenviar en ${esperaReenvio} s` : 'Reenviar código' }}
        </BotonBase>
      </div>
      <BotonBase tipo="submit" tamano="lg" bloque :cargando="cargando">Activar cuenta</BotonBase>
      <AvisoBanner>
        Al activar tu cuenta recibirás 150 fichas promocionales de bienvenida (no canjeables).
      </AvisoBanner>
    </form>
  </LayoutAutenticacion>
</template>

<style scoped>
.pasos {
  display: grid;
  gap: var(--espacio-2);
  margin: 0 0 var(--espacio-6);
  padding: 0;
  list-style: none;
  font-size: var(--texto-sm);
}
.pasos__item {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
}
.pasos__item--hecho {
  color: var(--color-marfil);
}
.pasos__item--hecho :deep(svg) {
  color: var(--color-exito);
}
.pasos__item--pendiente {
  color: var(--color-advertencia);
}
.verificacion {
  display: grid;
  gap: var(--espacio-5);
}
.verificacion__aviso {
  margin-bottom: var(--espacio-5);
}
.verificacion__tiempo {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--espacio-3);
  margin-top: calc(-1 * var(--espacio-2));
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.verificacion__vencido {
  color: var(--color-advertencia);
}
.listo {
  display: grid;
  gap: var(--espacio-5);
}
.listo__bono {
  display: flex;
  gap: var(--espacio-3);
  padding: var(--espacio-5);
  border-radius: var(--radio-md);
  background: var(--color-oro-velo);
  color: var(--color-marfil);
  font-size: var(--texto-lg);
}
.listo__bono :deep(svg) {
  flex: none;
  color: var(--color-oro);
}
.listo__nota {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
</style>
