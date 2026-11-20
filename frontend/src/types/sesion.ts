/** Roles del sistema (Apéndice E). El visitante es la ausencia de sesión. */
export type Rol = 'jugador' | 'administrador' | 'auditor_cumplimiento'

/** Valores de usuario.estado_cuenta (diagrama de estados, Apéndice C). */
export type EstadoCuenta =
  | 'pendiente_verificacion'
  | 'pendiente_activacion'
  | 'activa'
  | 'bloqueada'
  | 'pausada'
  | 'suspendida'
  | 'rechazada'

export interface UsuarioSesion {
  idUsuario: string
  nombreUsuario: string
  rol: Rol
  estadoCuenta: EstadoCuenta
}
