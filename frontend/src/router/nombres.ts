/**
 * Nombres de ruta de toda la aplicación (pantallas del prototipo).
 * Las rutas de negocio se registran en la iteración que construye su pantalla.
 */
export const RUTAS = {
  estado: 'estado-sistema',
  accesoDenegado: 'acceso-denegado',
  noEncontrada: 'no-encontrada',
  inicioSesion: 'inicio-sesion', // J01
  registro: 'registro', // J02
  verificacionCuenta: 'verificacion-cuenta', // J02b
  lobby: 'lobby', // J03
  billetera: 'billetera', // J04
  tragamonedas: 'tragamonedas', // J06
  ruleta: 'ruleta', // J07
  blackjack: 'blackjack', // J08
  adminEstadisticas: 'admin-estadisticas', // A01 (I4)
  adminAuditoria: 'admin-auditoria', // A04 (I4)
} as const

export type NombreRuta = (typeof RUTAS)[keyof typeof RUTAS]
