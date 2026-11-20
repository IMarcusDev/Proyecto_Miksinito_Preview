/** Cliente de IUsuarios por el gateway: registro, activación y sesión. */
import type {
  Perfil,
  RespuestaAcceso,
  RespuestaActivacion,
  RespuestaRegistro,
  SolicitudRegistro,
} from '@/types/usuarios'

import { http } from './http'

export async function registrar(datos: SolicitudRegistro): Promise<RespuestaRegistro> {
  return (await http.post<RespuestaRegistro>('/usuarios/registro', datos)).data
}

export async function activar(correo: string, codigo: string): Promise<RespuestaActivacion> {
  return (await http.post<RespuestaActivacion>('/usuarios/activacion', { correo, codigo })).data
}

export async function reenviarCodigo(correo: string): Promise<void> {
  await http.post('/usuarios/activacion/reenvio', { correo })
}

export async function iniciarSesion(
  correo: string,
  contrasena: string,
  codigoTotp?: string,
): Promise<RespuestaAcceso> {
  const cuerpo = { correo, contrasena, ...(codigoTotp ? { codigo_totp: codigoTotp } : {}) }
  return (await http.post<RespuestaAcceso>('/usuarios/sesion', cuerpo)).data
}

export async function renovarSesion(): Promise<RespuestaAcceso> {
  return (await http.post<RespuestaAcceso>('/usuarios/sesion/renovar')).data
}

export async function cerrarSesion(): Promise<void> {
  await http.post('/usuarios/sesion/cierre')
}

export async function consultarPerfil(): Promise<Perfil> {
  return (await http.get<Perfil>('/usuarios/yo')).data
}
