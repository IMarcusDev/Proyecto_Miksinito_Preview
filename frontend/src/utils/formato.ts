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

const formatoEntero = new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 0 })
const formatoUsd = new Intl.NumberFormat(LOCALE, {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

/** 12500 → "12.500" (separador de miles de Ecuador). */
export function formatearFichas(cantidad: number): string {
  return formatoEntero.format(cantidad)
}

/** "250.00" → "USD 250,00" (dinero simulado). */
export function formatearUsd(valor: string | number): string {
  return `USD ${formatoUsd.format(Number(valor))}`
}

/** Iniciales para el avatar: "Ana Torres" → "AT". */
export function iniciales(nombre: string): string {
  return nombre
    .split(/[\s._-]+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((parte) => parte[0]?.toUpperCase() ?? '')
    .join('')
}
