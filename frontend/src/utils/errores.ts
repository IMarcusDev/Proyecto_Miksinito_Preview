/** Ubica los errores del servidor junto al campo del formulario que los causó. */
import { ErrorApi, normalizarError } from '@/services/http'

export interface ErroresFormulario {
  campos: Record<string, string>
  general: string | null
}

/**
 * ``mapa`` relaciona códigos de error con campos (p. ej. ``CEDULA_REGISTRADA: 'cedula'``).
 * Los errores de validación de Pydantic llegan en ``detalles`` con ``campo = body.<nombre>``.
 */
export function erroresDe(fallo: unknown, mapa: Record<string, string>): ErroresFormulario {
  const error = fallo instanceof ErrorApi ? fallo : normalizarError(fallo)
  const campos: Record<string, string> = {}
  for (const detalle of error.detalles) {
    const partes = detalle.campo.split('.')
    const nombre = partes[partes.length - 1]
    if (nombre) campos[nombre] = 'Revisa este dato.'
  }
  const campo = mapa[error.codigo]
  if (campo) {
    campos[campo] = error.regla ? `${error.mensaje} (${error.regla})` : error.mensaje
    return { campos, general: null }
  }
  return { campos, general: error.detalles.length ? 'Revisa los datos marcados.' : error.mensaje }
}
