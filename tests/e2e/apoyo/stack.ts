/** Apoyo de las E2E: datos de prueba, código desde Mailpit y precondiciones en bd_usuarios. */
import { createHmac, randomInt, randomUUID } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

import pg from 'pg'
import { expect, type Page } from '@playwright/test'

const RAIZ = resolve(import.meta.dirname, '..', '..', '..')

function variables(): Record<string, string> {
  const texto = readFileSync(resolve(RAIZ, '.env'), 'utf8')
  const pares = texto
    .split('\n')
    .filter((l) => /^[A-Z][A-Z0-9_]*=/.test(l))
    .map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim()] as const)
  return {
    ...Object.fromEntries(pares),
    ...(process.env as Record<string, string>),
  }
}

function digitoVerificador(nueve: string): number {
  let suma = 0
  ;[...nueve].forEach((d, i) => {
    const p = Number(d) * (i % 2 === 0 ? 2 : 1)
    suma += p > 9 ? p - 9 : p
  })
  return (10 - (suma % 10)) % 10
}

/** Cédula válida de Guayas (09): el mock de identidad la confirma (población sintética). */
export function cedulaSintetica(): string {
  const nueve = `09${randomInt(6)}${String(randomInt(1_000_000)).padStart(6, '0')}`
  return nueve + digitoVerificador(nueve)
}

export function fechaHaceAnios(anios: number): string {
  const hoy = new Date()
  return `${hoy.getFullYear() - anios}-${String(hoy.getMonth() + 1).padStart(2, '0')}-10`
}

export interface Aspirante {
  nombres: string
  apellidos: string
  cedula: string
  fechaNacimiento: string
  correo: string
  usuario: string
  contrasena: string
}

export function nuevoAspirante(anios = 20): Aspirante {
  const sufijo = randomUUID().slice(0, 8)
  return {
    nombres: 'Ana',
    apellidos: 'Torres',
    cedula: cedulaSintetica(),
    fechaNacimiento: fechaHaceAnios(anios),
    correo: `ana.${sufijo}@correo.ec`,
    usuario: `ana.${sufijo}`,
    contrasena: 'Ruleta2026segura',
  }
}

export async function codigoDeCorreo(correo: string): Promise<string> {
  const url = process.env.URL_MAILPIT ?? 'http://localhost:8025'
  for (let intento = 0; intento < 40; intento++) {
    const respuesta = await fetch(
      `${url}/api/v1/search?query=${encodeURIComponent(`to:"${correo}"`)}`,
    )
    const datos = (await respuesta.json()) as {
      messages?: { Subject: string }[]
    }
    const codigo = datos.messages?.[0]?.Subject.match(/^(\d{6})/)?.[1]
    if (codigo) return codigo
    await new Promise((r) => setTimeout(r, 500))
  }
  throw new Error(`No llegó el código a ${correo}`)
}

/**
 * Precondición de PA-03: compras de días anteriores registradas como transacciones, para que
 * el saldo siga siendo igual a la suma del historial (KPI-01).
 */
export async function registrarComprasAnteriores(correo: string, montos: number[]): Promise<void> {
  const cliente = new pg.Client({
    host: 'localhost',
    port: 5433,
    user: 'app_usuarios',
    password: variables().CLAVE_APP_USUARIOS,
    database: 'bd_usuarios',
  })
  await cliente.connect()
  try {
    const { rows } = await cliente.query<{
      id_billetera: string
      saldo_regular: number
    }>(
      'SELECT b.id_billetera, b.saldo_regular FROM billetera b JOIN usuario u ON u.id_usuario = b.id_usuario WHERE u.correo = $1',
      [correo],
    )
    const billetera = rows[0]
    if (!billetera) throw new Error('El jugador no tiene billetera')
    let saldo = billetera.saldo_regular
    for (const monto of montos) {
      saldo += monto
      await cliente.query(
        `INSERT INTO transaccion (id_transaccion, id_billetera, id_paquete, tipo_transaccion, tipo_ficha,
           monto_fichas, valor_simulado, saldo_resultante, fecha_transaccion)
         SELECT $1, $2, id_paquete, 'compra', 'regular', $3::int, $3::int * 0.10, $4::int, now() - interval '1 day'
         FROM paquete_fichas WHERE cantidad_fichas = $3::int`,
        [randomUUID(), billetera.id_billetera, monto, saldo],
      )
    }
    await cliente.query('UPDATE billetera SET saldo_regular = $1 WHERE id_billetera = $2', [
      saldo,
      billetera.id_billetera,
    ])
  } finally {
    await cliente.end()
  }
}

export async function gastarBonoAnterior(correo: string): Promise<void> {
  const cliente = new pg.Client({
    host: 'localhost',
    port: 5433,
    user: 'app_usuarios',
    password: variables().CLAVE_APP_USUARIOS,
    database: 'bd_usuarios',
  })
  await cliente.connect()
  try {
    await cliente.query(
      `WITH bono AS (
      SELECT b.id_billetera, b.saldo_promocional FROM billetera b JOIN usuario u USING (id_usuario)
      WHERE u.correo = $1 AND b.saldo_promocional > 0
    ), gasto AS (
      INSERT INTO transaccion (id_transaccion, id_billetera, tipo_transaccion, tipo_ficha,
        monto_fichas, saldo_resultante, fecha_transaccion)
      SELECT $2, id_billetera, 'apuesta', 'promocional', saldo_promocional, 0, now() - interval '1 day'
      FROM bono RETURNING id_billetera
    ) UPDATE billetera SET saldo_promocional = 0 WHERE id_billetera IN (SELECT id_billetera FROM gasto)`,
      [correo, randomUUID()],
    )
  } finally {
    await cliente.end()
  }
}

export async function conTiradaDeterminista(probar: () => Promise<void>): Promise<void> {
  const cliente = new pg.Client({
    host: 'localhost',
    port: 5434,
    user: 'app_orquestador',
    password: variables().CLAVE_APP_ORQUESTADOR,
    database: 'bd_juegos',
  })
  await cliente.connect()
  try {
    await cliente.query('SELECT pg_advisory_lock(60204)')
    const { rows } = await cliente.query<{ ruta_servicio: string }>(
      "SELECT ruta_servicio FROM juego WHERE nombre_juego = 'Tragamonedas'",
    )
    const ruta = rows[0]?.ruta_servicio
    if (!ruta) throw new Error('El catálogo debe incluir el tragamonedas')
    await cliente.query("UPDATE juego SET ruta_servicio = $1 WHERE nombre_juego = 'Tragamonedas'", [
      process.env.URL_JUEGO_PRUEBA ?? 'http://juego-prueba:8010',
    ])
    try {
      await probar()
    } finally {
      await cliente.query(
        "UPDATE juego SET ruta_servicio = $1 WHERE nombre_juego = 'Tragamonedas'",
        [ruta],
      )
    }
  } finally {
    await cliente.end()
  }
}

export async function sinDesbordeHorizontal(pagina: Page): Promise<void> {
  const desborde = await pagina.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  )
  expect(desborde).toBeLessThanOrEqual(0)
}

export async function registrar(pagina: Page, a: Aspirante): Promise<void> {
  await pagina.goto('/registro')
  await pagina.getByLabel('Nombres', { exact: true }).fill(a.nombres)
  await pagina.getByLabel('Apellidos', { exact: true }).fill(a.apellidos)
  await pagina.getByLabel('Cédula de identidad', { exact: true }).fill(a.cedula)
  await pagina.getByLabel('Fecha de nacimiento', { exact: true }).fill(a.fechaNacimiento)
  await pagina.getByLabel('Correo electrónico', { exact: true }).fill(a.correo)
  await pagina.getByLabel('Nombre de usuario', { exact: true }).fill(a.usuario)
  await pagina.getByLabel('Contraseña', { exact: true }).fill(a.contrasena)
  await pagina.getByLabel('Confirmar contraseña', { exact: true }).fill(a.contrasena)
  await pagina.getByText('Acepto el tratamiento de mis datos personales').click()
  await sinDesbordeHorizontal(pagina)
  await pagina.getByRole('button', { name: 'Crear cuenta' }).click()
}

export async function activarEIngresar(pagina: Page, a: Aspirante): Promise<void> {
  await expect(pagina).toHaveURL(/\/verificacion/)
  const codigo = await codigoDeCorreo(a.correo)
  await pagina.getByLabel('Dígito 1 de 6', { exact: true }).fill(codigo)
  await expect(pagina.getByRole('heading', { name: 'Cuenta activa' })).toBeVisible()
  await expect(pagina.getByText('150')).toBeVisible()
  await pagina.getByRole('button', { name: 'Iniciar sesión' }).click()
  await pagina.getByLabel('Contraseña', { exact: true }).fill(a.contrasena)
  await pagina.getByRole('button', { name: 'Ingresar' }).click()
  await expect(pagina).toHaveURL(/\/lobby$/)
}

export async function registrarYActivarJugador(pagina: Page, jugador: Aspirante): Promise<void> {
  await registrar(pagina, jugador)
  await activarEIngresar(pagina, jugador)
}

function codigoTotp(secreto: string): string {
  const alfabeto = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
  const bits = Array.from(secreto.toUpperCase().replace(/=+$/, ''), (letra) =>
    alfabeto.indexOf(letra).toString(2).padStart(5, '0'),
  ).join('')
  const clave = Buffer.from((bits.match(/[01]{8}/g) ?? []).map((byte) => parseInt(byte, 2)))
  const contador = Buffer.alloc(8)
  contador.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30_000)))
  const hmac = createHmac('sha1', clave).update(contador).digest()
  const inicio = (hmac.at(-1) ?? 0) & 15
  return String((hmac.readUInt32BE(inicio) & 0x7fffffff) % 1_000_000).padStart(6, '0')
}

export async function ingresarConTotp(pagina: Page, rol: 'ADMIN_PRUEBA' | 'AUDITOR_PRUEBA'): Promise<void> {
  const config = variables()
  await pagina.goto('/iniciar-sesion')
  await pagina.getByLabel('Correo electrónico').fill(config[`${rol}_CORREO`] ?? '')
  await pagina.getByLabel('Contraseña', { exact: true }).fill(config[`${rol}_CLAVE`] ?? '')
  await pagina.getByRole('button', { name: 'Ingresar' }).click()
  const campo = pagina.getByLabel('Dígito 1 de 6', { exact: true })
  await campo.fill(codigoTotp(config[`${rol}_TOTP`] ?? ''))
}
