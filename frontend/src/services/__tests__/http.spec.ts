import { AxiosError, AxiosHeaders, type AxiosAdapter, type InternalAxiosRequestConfig } from 'axios'
import { afterEach, describe, expect, it } from 'vitest'

import { consultarSaludSistema } from '../salud'
import {
  CABECERA_ID_SOLICITUD,
  ErrorApi,
  configurarProveedorToken,
  crearClienteHttp,
  generarIdSolicitud,
  normalizarError,
} from '../http'

function respuesta(estado: number, datos: unknown): AxiosAdapter {
  return async (config) => {
    const resultado = { data: datos, status: estado, statusText: '', headers: {}, config }
    const valida = config.validateStatus?.(estado) ?? (estado >= 200 && estado < 300)
    if (valida) return resultado
    throw new AxiosError('fallo', 'ERR_BAD_RESPONSE', config, null, resultado)
  }
}

const config = (): InternalAxiosRequestConfig => ({
  headers: new AxiosHeaders({ [CABECERA_ID_SOLICITUD]: 'id-1' }),
})

describe('cliente HTTP', () => {
  afterEach(() => configurarProveedorToken(() => null))

  it('apunta al gateway y envía un X-Request-ID por solicitud', async () => {
    const cliente = crearClienteHttp()
    const vistos: string[] = []
    const adaptador: AxiosAdapter = async (cfg) => {
      vistos.push(String(cfg.headers[CABECERA_ID_SOLICITUD]))
      expect(cfg.baseURL).toBe('/api')
      expect(cfg.headers.Authorization).toBeUndefined()
      return { data: {}, status: 200, statusText: 'OK', headers: {}, config: cfg }
    }
    await cliente.get('/a', { adapter: adaptador })
    await cliente.get('/b', { adapter: adaptador })
    expect(vistos[0]).toMatch(/^[0-9a-f]{32}$/)
    expect(vistos[0]).not.toBe(vistos[1])
  })

  it('convierte el error común del servidor en ErrorApi con la regla', async () => {
    const cliente = crearClienteHttp()
    const cuerpo = {
      codigo: 'LIMITE_DIARIO_ALCANZADO',
      mensaje: 'Límite alcanzado.',
      regla: 'RN-11',
    }
    const fallo = await cliente
      .get('/apuestas', { adapter: respuesta(422, cuerpo) })
      .catch((error: unknown) => error)

    expect(fallo).toBeInstanceOf(ErrorApi)
    expect(fallo).toMatchObject({
      codigo: 'LIMITE_DIARIO_ALCANZADO',
      message: 'Límite alcanzado.',
      regla: 'RN-11',
      estadoHttp: 422,
    })
  })

  it('genera identificadores hexadecimales de 32 caracteres', () => {
    expect(generarIdSolicitud()).toMatch(/^[0-9a-f]{32}$/)
  })
})

describe('normalizarError', () => {
  it('sin respuesta: sin conexión', () => {
    const error = normalizarError(new AxiosError('red', 'ERR_NETWORK', config()))
    expect(error.codigo).toBe('SIN_CONEXION')
    expect(error.idSolicitud).toBe('id-1')
  })

  it('tiempo agotado', () => {
    expect(normalizarError(new AxiosError('lento', 'ECONNABORTED', config())).codigo).toBe(
      'TIEMPO_AGOTADO',
    )
  })

  it('respuesta sin el formato común', () => {
    const resp = { data: '<html>', status: 502, statusText: '', headers: {}, config: config() }
    const error = normalizarError(new AxiosError('x', 'ERR', config(), null, resp))
    expect(error.codigo).toBe('ERROR_HTTP_502')
    expect(error.estadoHttp).toBe(502)
  })

  it('error que no es de Axios', () => {
    expect(normalizarError(new Error('x')).codigo).toBe('ERROR_DESCONOCIDO')
  })
})

describe('consultarSaludSistema', () => {
  it('acepta el 503 porque trae el detalle de cada servicio', async () => {
    const { http } = await import('../http')
    const original = http.defaults.adapter
    const degradada = { estado: 'degradado', version_gateway: '0.0.1', servicios: {} }
    http.defaults.adapter = respuesta(503, degradada)
    try {
      await expect(consultarSaludSistema()).resolves.toEqual(degradada)
    } finally {
      http.defaults.adapter = original
    }
  })
})
