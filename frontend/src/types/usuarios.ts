/** Tipos de IUsuarios: cuentas, sesión y billetera (respuestas de /api/usuarios y /api/billetera). */
import type { EstadoCuenta, Rol } from './sesion'

export interface SolicitudRegistro {
  nombres: string
  apellidos: string
  cedula: string
  fecha_nacimiento: string
  correo: string
  nombre_usuario: string
  contrasena: string
  consentimiento_datos: boolean
}

export interface RespuestaRegistro {
  id_usuario: string
  estado_cuenta: EstadoCuenta
  mensaje: string
}

export interface RespuestaActivacion {
  estado_cuenta: 'activa'
  saldo_promocional: number
  bono_acreditado: boolean
}

export interface UsuarioRespuesta {
  id_usuario: string
  nombre_usuario: string
  rol: Rol
  estado_cuenta: EstadoCuenta
}

export interface RespuestaAcceso {
  segundo_factor_requerido: boolean
  enrolamiento?: { uri: string; secreto: string }
  token_acceso?: string
  tipo_token?: 'Bearer'
  expira_en?: string
  usuario?: UsuarioRespuesta
}

export interface Perfil extends UsuarioRespuesta {
  correo: string
  nombres: string
  apellidos: string
  cedula_enmascarada: string
  ultimo_acceso: string | null
}

export interface Saldo {
  saldo_regular: number
  saldo_promocional: number
  saldo_total: number
  compras_hoy: number
  limite_compras: number
  fecha_actualizacion: string
}

export interface Paquete {
  id_paquete: string
  cantidad_fichas: number
  precio_simulado: string
}

export interface Comprobante {
  id_transaccion: string
  cantidad_fichas: number
  valor_simulado: string
  fecha_transaccion: string
  saldo: Saldo
}

export interface Movimiento {
  id_transaccion: string
  tipo_transaccion: 'compra' | 'canje' | 'bono' | 'apuesta' | 'premio' | 'devolucion'
  tipo_ficha: 'regular' | 'promocional'
  monto_fichas: number
  saldo_resultante: number
  valor_simulado: string | null
  fecha_transaccion: string
}

export interface PaginaMovimientos {
  total: number
  pagina: number
  tamano: number
  movimientos: Movimiento[]
}
