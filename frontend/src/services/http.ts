/**
 * Cliente HTTP único hacia el API Gateway. Es el único módulo que habla con la API.
 * La SPA no contiene lógica de negocio: solo envía solicitudes y muestra respuestas (RNF-03).
 */
import axios, { AxiosError, type AxiosInstance, type InternalAxiosRequestConfig } from 'axios'

import type { CuerpoError } from '@/types/api'

export const CABECERA_ID_SOLICITUD = 'X-Request-ID'

/** Error de la API con el formato común: `{codigo, mensaje, regla}`. */
export class ErrorApi extends Error {
  constructor(
    readonly codigo: string,
    mensaje: string,
    readonly estadoHttp: number | null,
    readonly regla?: string,
    readonly idSolicitud?: string,
  ) {
    super(mensaje)
    this.name = 'ErrorApi'
  }

  /** Mensaje legible para mostrar al usuario. */
  get mensaje(): string {
    return this.message
  }
}

type ProveedorToken = () => string | null
let proveedorToken: ProveedorToken = () => null

/** La store de sesión registra aquí cómo obtener el token (evita dependencias circulares). */
export function configurarProveedorToken(proveedor: ProveedorToken): void {
  proveedorToken = proveedor
}

export function generarIdSolicitud(): string {
  return crypto.randomUUID().replace(/-/g, '')
}

function esCuerpoError(datos: unknown): datos is CuerpoError {
  return (
    typeof datos === 'object' &&
    datos !== null &&
    typeof (datos as CuerpoError).codigo === 'string' &&
    typeof (datos as CuerpoError).mensaje === 'string'
  )
}

/** Convierte cualquier fallo de Axios en un `ErrorApi` con un mensaje accionable. */
export function normalizarError(error: unknown): ErrorApi {
  if (!(error instanceof AxiosError)) {
    return new ErrorApi('ERROR_DESCONOCIDO', 'Ocurrió un error inesperado.', null)
  }
  const idSolicitud = error.config?.headers?.[CABECERA_ID_SOLICITUD] as string | undefined
  const respuesta = error.response
  if (!respuesta) {
    const codigo = error.code === 'ECONNABORTED' ? 'TIEMPO_AGOTADO' : 'SIN_CONEXION'
    const mensaje =
      codigo === 'TIEMPO_AGOTADO'
        ? 'El servidor tardó demasiado en responder. Intenta de nuevo.'
        : 'No hay conexión con el servidor. Revisa tu red e intenta de nuevo.'
    return new ErrorApi(codigo, mensaje, null, undefined, idSolicitud)
  }
  if (esCuerpoError(respuesta.data)) {
    const { codigo, mensaje, regla } = respuesta.data
    return new ErrorApi(codigo, mensaje, respuesta.status, regla, idSolicitud)
  }
  return new ErrorApi(
    `ERROR_HTTP_${respuesta.status}`,
    'El servidor respondió con un error inesperado.',
    respuesta.status,
    undefined,
    idSolicitud,
  )
}

function agregarCabeceras(config: InternalAxiosRequestConfig): InternalAxiosRequestConfig {
  config.headers.set(CABECERA_ID_SOLICITUD, generarIdSolicitud())
  const token = proveedorToken()
  if (token) {
    config.headers.set('Authorization', `Bearer ${token}`)
  }
  return config
}

export function crearClienteHttp(): AxiosInstance {
  const cliente = axios.create({
    baseURL: '/api',
    timeout: 10_000,
    headers: { Accept: 'application/json' },
  })
  cliente.interceptors.request.use(agregarCabeceras)
  cliente.interceptors.response.use(undefined, (error: unknown) =>
    Promise.reject(normalizarError(error)),
  )
  return cliente
}

export const http = crearClienteHttp()
