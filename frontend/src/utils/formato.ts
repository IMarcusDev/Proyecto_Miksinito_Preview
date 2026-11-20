/** Formatos de presentación para Ecuador (es-EC, America/Guayaquil). */

export const ZONA_HORARIA = 'America/Guayaquil'
export const LOCALE = 'es-EC'

const formatoHora = new Intl.DateTimeFormat(LOCALE, {
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
  timeZone: ZONA_HORARIA,
})

export function formatearHora(fecha: Date): string {
  return formatoHora.format(fecha)
}

export function formatearLatencia(milisegundos: number | null): string {
  if (milisegundos === null) return 'sin respuesta'
  if (milisegundos < 1) return '< 1 ms'
  return `${Math.round(milisegundos)} ms`
}
