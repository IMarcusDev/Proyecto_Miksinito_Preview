<script setup lang="ts">
/**
 * J02 Registro (RF-01). La SPA solo revisa que los campos estén completos y con formato;
 * dígito verificador, edad, duplicados e identidad los valida el servidor (RF-02).
 */
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import AvisoBanner from '@/components/base/AvisoBanner.vue'
import BotonBase from '@/components/base/BotonBase.vue'
import CampoTexto from '@/components/base/CampoTexto.vue'
import CasillaVerificacion from '@/components/base/CasillaVerificacion.vue'
import LayoutAutenticacion from '@/components/layout/LayoutAutenticacion.vue'
import { RUTAS } from '@/router/nombres'
import { registrar } from '@/services/usuarios'
import { erroresDe } from '@/utils/errores'

const router = useRouter()

const datos = reactive({
  nombres: '',
  apellidos: '',
  cedula: '',
  fecha_nacimiento: '',
  correo: '',
  nombre_usuario: '',
  contrasena: '',
  confirmacion: '',
  consentimiento_datos: false,
})
const errores = ref<Record<string, string>>({})
const errorGeneral = ref<string | null>(null)
const cargando = ref(false)

const CAMPO_POR_CODIGO: Record<string, string> = {
  CEDULA_FORMATO_INVALIDO: 'cedula',
  CEDULA_INVALIDA: 'cedula',
  CEDULA_DIGITO_VERIFICADOR: 'cedula',
  CEDULA_REGISTRADA: 'cedula',
  IDENTIDAD_NO_CONFIRMADA: 'fecha_nacimiento',
  MENOR_DE_EDAD: 'fecha_nacimiento',
  FECHA_NACIMIENTO_INVALIDA: 'fecha_nacimiento',
  CORREO_REGISTRADO: 'correo',
  NOMBRE_USUARIO_EN_USO: 'nombre_usuario',
  CONTRASENA_DEBIL: 'contrasena',
  CONSENTIMIENTO_REQUERIDO: 'consentimiento_datos',
}

function validarFormato(): boolean {
  const e: Record<string, string> = {}
  const requeridos: [keyof typeof datos, string][] = [
    ['nombres', 'Escribe tus nombres.'],
    ['apellidos', 'Escribe tus apellidos.'],
    ['fecha_nacimiento', 'Indica tu fecha de nacimiento.'],
    ['correo', 'Escribe tu correo.'],
    ['nombre_usuario', 'Elige un nombre de usuario.'],
  ]
  for (const [campo, mensaje] of requeridos) if (!String(datos[campo]).trim()) e[campo] = mensaje
  if (!/^\d{10}$/.test(datos.cedula)) e.cedula = 'La cédula tiene 10 dígitos.'
  if (datos.correo && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(datos.correo))
    e.correo = 'Revisa el formato del correo.'
  if (datos.nombre_usuario && !/^[a-z0-9._-]{3,40}$/.test(datos.nombre_usuario))
    e.nombre_usuario = 'De 3 a 40 caracteres: minúsculas, números, punto, guion o guion bajo.'
  if (
    datos.contrasena.length < 10 ||
    !/[a-zA-ZñÑ]/.test(datos.contrasena) ||
    !/\d/.test(datos.contrasena)
  )
    e.contrasena = 'Al menos 10 caracteres, con letras y números.'
  if (datos.confirmacion !== datos.contrasena) e.confirmacion = 'Las contraseñas no coinciden.'
  if (!datos.consentimiento_datos)
    e.consentimiento_datos = 'Necesitamos tu consentimiento para registrarte.'
  errores.value = e
  return Object.keys(e).length === 0
}

async function crearCuenta(): Promise<void> {
  errorGeneral.value = null
  if (!validarFormato()) return
  cargando.value = true
  try {
    const solicitud = {
      nombres: datos.nombres.trim(),
      apellidos: datos.apellidos.trim(),
      cedula: datos.cedula,
      fecha_nacimiento: datos.fecha_nacimiento,
      correo: datos.correo.trim(),
      nombre_usuario: datos.nombre_usuario,
      contrasena: datos.contrasena,
      consentimiento_datos: datos.consentimiento_datos,
    }
    const resultado = await registrar(solicitud)
    await router.push({
      name: RUTAS.verificacionCuenta,
      query: { correo: solicitud.correo, estado: resultado.estado_cuenta },
    })
  } catch (fallo) {
    const resultado = erroresDe(fallo, CAMPO_POR_CODIGO)
    errores.value = resultado.campos
    errorGeneral.value = resultado.general
  } finally {
    cargando.value = false
  }
}
</script>

<template>
  <LayoutAutenticacion titulo="Crear cuenta" subtitulo="Completa tus datos para empezar a jugar.">
    <AvisoBanner v-if="errorGeneral" tono="peligro" class="registro__aviso">{{
      errorGeneral
    }}</AvisoBanner>
    <form class="registro" novalidate @submit.prevent="crearCuenta">
      <div class="registro__par">
        <CampoTexto
          v-model="datos.nombres"
          etiqueta="Nombres"
          autocompletar="given-name"
          :error="errores.nombres"
          requerido
        />
        <CampoTexto
          v-model="datos.apellidos"
          etiqueta="Apellidos"
          autocompletar="family-name"
          :error="errores.apellidos"
          requerido
        />
      </div>
      <div class="registro__par">
        <CampoTexto
          v-model="datos.cedula"
          etiqueta="Cédula de identidad"
          modo-entrada="numeric"
          :longitud-maxima="10"
          :error="errores.cedula"
          requerido
        />
        <CampoTexto
          v-model="datos.fecha_nacimiento"
          etiqueta="Fecha de nacimiento"
          tipo="date"
          autocompletar="bday"
          :error="errores.fecha_nacimiento"
          requerido
        />
      </div>
      <CampoTexto
        v-model="datos.correo"
        etiqueta="Correo electrónico"
        tipo="email"
        autocompletar="email"
        :error="errores.correo"
        requerido
      />
      <CampoTexto
        v-model="datos.nombre_usuario"
        etiqueta="Nombre de usuario"
        autocompletar="username"
        ayuda="Así te verán en la mesa. Minúsculas, números, punto o guion."
        :error="errores.nombre_usuario"
        requerido
      />
      <div class="registro__par">
        <CampoTexto
          v-model="datos.contrasena"
          etiqueta="Contraseña"
          tipo="password"
          autocompletar="new-password"
          ayuda="10 caracteres o más, con letras y números."
          :error="errores.contrasena"
          requerido
        />
        <CampoTexto
          v-model="datos.confirmacion"
          etiqueta="Confirmar contraseña"
          tipo="password"
          autocompletar="new-password"
          :error="errores.confirmacion"
          requerido
        />
      </div>
      <CasillaVerificacion
        v-model="datos.consentimiento_datos"
        :error="errores.consentimiento_datos"
      >
        Acepto el tratamiento de mis datos personales (LOPDP). Mi cédula y fecha de nacimiento se
        guardan cifradas y solo se usan para verificar mi identidad y edad.
      </CasillaVerificacion>

      <BotonBase tipo="submit" tamano="lg" bloque :cargando="cargando">Crear cuenta</BotonBase>
      <p v-if="cargando" class="registro__espera" role="status">
        Verificando tu identidad con el servicio de verificación. Puede tardar unos segundos.
      </p>
      <p class="registro__alterno">
        ¿Ya tienes una cuenta?
        <RouterLink :to="{ name: RUTAS.inicioSesion }">Inicia sesión</RouterLink>
      </p>
    </form>
  </LayoutAutenticacion>
</template>

<style scoped>
.registro {
  display: grid;
  gap: var(--espacio-5);
}
.registro__aviso {
  margin-bottom: var(--espacio-5);
}
.registro__par {
  display: grid;
  gap: var(--espacio-5);
}
.registro__espera,
.registro__alterno {
  color: var(--color-salvia);
  font-size: var(--texto-sm);
  text-align: center;
}
.registro__alterno a {
  font-weight: 600;
}
@media (min-width: 30rem) {
  .registro__par {
    grid-template-columns: 1fr 1fr;
    gap: var(--espacio-4);
  }
}
</style>
