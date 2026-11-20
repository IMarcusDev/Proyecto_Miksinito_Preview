<script setup lang="ts">
/** J01 Inicio de sesión. Administrador y auditor completan un segundo paso con TOTP (RNF-02). */
import { KeyRound } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import CampoTexto from '@/components/base/CampoTexto.vue'
import EntradaCodigo from '@/components/base/EntradaCodigo.vue'
import LayoutAutenticacion from '@/components/layout/LayoutAutenticacion.vue'
import { INICIO_POR_ROL } from '@/router/guardias'
import { RUTAS } from '@/router/nombres'
import { ErrorApi } from '@/services/http'
import { iniciarSesion } from '@/services/usuarios'
import { useSesionStore } from '@/stores/sesion'
import { erroresDe } from '@/utils/errores'

const sesion = useSesionStore()
const router = useRouter()
const ruta = useRoute()

const correo = ref(typeof ruta.query.correo === 'string' ? ruta.query.correo : '')
const contrasena = ref('')
const codigoTotp = ref('')
const fase = ref<'credenciales' | 'segundo-factor'>('credenciales')
const enrolamiento = ref<{ uri: string; secreto: string } | null>(null)
const cargando = ref(false)
const error = ref<string | null>(null)
const errorCampos = ref<Record<string, string>>({})
const sesionExpirada = ref(sesion.motivoCierre === 'expirada')

const secretoAgrupado = computed(
  () => enrolamiento.value?.secreto.match(/.{1,4}/g)?.join(' ') ?? '',
)

async function enviar(): Promise<void> {
  error.value = null
  errorCampos.value = {}
  if (fase.value === 'segundo-factor' && codigoTotp.value.length !== 6) {
    error.value = 'Ingresa los 6 dígitos de tu aplicación autenticadora.'
    return
  }
  cargando.value = true
  try {
    const respuesta = await iniciarSesion(
      correo.value.trim(),
      contrasena.value,
      fase.value === 'segundo-factor' ? codigoTotp.value : undefined,
    )
    if (respuesta.segundo_factor_requerido && !respuesta.token_acceso) {
      fase.value = 'segundo-factor'
      enrolamiento.value = respuesta.enrolamiento ?? enrolamiento.value
      return
    }
    if (sesion.desdeRespuesta(respuesta) && sesion.rol) {
      const destino = typeof ruta.query.redirigir === 'string' ? ruta.query.redirigir : null
      await router.replace(destino ?? { name: INICIO_POR_ROL[sesion.rol] })
    }
  } catch (fallo) {
    if (fallo instanceof ErrorApi && fallo.codigo === 'CUENTA_PENDIENTE_ACTIVACION') {
      await router.push({ name: RUTAS.verificacionCuenta, query: { correo: correo.value.trim() } })
      return
    }
    const resultado = erroresDe(fallo, {})
    errorCampos.value = resultado.campos
    error.value = resultado.general
    if (fase.value === 'segundo-factor') codigoTotp.value = ''
  } finally {
    cargando.value = false
  }
}

function volver(): void {
  fase.value = 'credenciales'
  codigoTotp.value = ''
  error.value = null
}
</script>

<template>
  <LayoutAutenticacion
    :titulo="fase === 'credenciales' ? 'Iniciar sesión' : 'Verificación en dos pasos'"
    :subtitulo="
      fase === 'credenciales'
        ? 'Ingresa con tu correo y contraseña.'
        : 'Tu rol exige un segundo factor. Abre tu aplicación autenticadora.'
    "
  >
    <AvisoBanner v-if="sesionExpirada && !error" tono="advertencia" class="formulario__aviso">
      Tu sesión se cerró tras 30 minutos sin actividad. Vuelve a ingresar.
    </AvisoBanner>
    <AvisoBanner v-if="error" tono="peligro" class="formulario__aviso">{{ error }}</AvisoBanner>

    <form class="formulario" novalidate @submit.prevent="enviar">
      <template v-if="fase === 'credenciales'">
        <CampoTexto
          v-model="correo"
          etiqueta="Correo electrónico"
          tipo="email"
          autocompletar="email"
          :error="errorCampos.correo"
          requerido
        />
        <CampoTexto
          v-model="contrasena"
          etiqueta="Contraseña"
          tipo="password"
          autocompletar="current-password"
          :error="errorCampos.contrasena"
          requerido
        />
      </template>

      <template v-else>
        <div v-if="enrolamiento" class="enrolamiento">
          <p class="enrolamiento__titulo">
            <KeyRound :size="18" aria-hidden="true" /> Primer acceso
          </p>
          <p>
            Agrega esta clave en Google Authenticator, Aegis o una aplicación similar. Después
            escribe el código de 6 dígitos que muestre.
          </p>
          <p class="enrolamiento__secreto cifra">{{ secretoAgrupado }}</p>
          <a class="enrolamiento__enlace" :href="enrolamiento.uri">Abrir en la aplicación</a>
        </div>
        <EntradaCodigo
          v-model="codigoTotp"
          etiqueta="Código de la aplicación autenticadora"
          :invalido="Boolean(error)"
          @completo="enviar"
        />
      </template>

      <BotonBase tipo="submit" tamano="lg" bloque :cargando="cargando">
        {{ fase === 'credenciales' ? 'Ingresar' : 'Verificar e ingresar' }}
      </BotonBase>

      <p v-if="fase === 'credenciales'" class="formulario__alterno">
        ¿No tienes una cuenta?
        <RouterLink :to="{ name: RUTAS.registro }">Regístrate</RouterLink>
      </p>
      <BotonBase v-else variante="fantasma" bloque @click="volver">Usar otra cuenta</BotonBase>
    </form>
  </LayoutAutenticacion>
</template>

<style scoped>
.formulario {
  display: grid;
  gap: var(--espacio-5);
}
.formulario__aviso {
  margin-bottom: var(--espacio-5);
}
.formulario__alterno {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
  text-align: center;
}
.formulario__alterno a {
  font-weight: 600;
}
.enrolamiento {
  display: grid;
  gap: var(--espacio-2);
  padding: var(--espacio-4);
  border: 1px dashed color-mix(in srgb, var(--color-oro) 50%, transparent);
  border-radius: var(--radio-md);
  color: var(--color-salvia);
  font-size: var(--texto-sm);
}
.enrolamiento__titulo {
  display: flex;
  align-items: center;
  gap: var(--espacio-2);
  color: var(--color-oro-claro);
  font-weight: 600;
}
.enrolamiento__secreto {
  padding: var(--espacio-2) var(--espacio-3);
  border-radius: var(--radio-sm);
  background: var(--color-pano);
  color: var(--color-marfil);
  font-size: var(--texto-base);
  letter-spacing: 0.08em;
  word-break: break-all;
}
.enrolamiento__enlace {
  font-weight: 600;
}
</style>
