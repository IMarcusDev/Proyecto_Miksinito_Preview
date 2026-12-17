/** Apoyo de las E2E: datos de prueba, código desde Mailpit y precondiciones en bd_usuarios. */
import { randomInt, randomUUID } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

import pg from 'pg'

const RAIZ = resolve(import.meta.dirname, '..', '..', '..')

function variables(): Record<string, string> {
  const texto = readFileSync(resolve(RAIZ, '.env'), 'utf8')
  const pares = texto
    .split('\n')
    .filter((l) => /^[A-Z][A-Z0-9_]*=/.test(l))
    .map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim()] as const)
  return { ...Object.fromEntries(pares), ...(process.env as Record<string, string>) }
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
    const respuesta = await fetch(`${url}/api/v1/search?query=${encodeURIComponent(`to:"${correo}"`)}`)
    const datos = (await respuesta.json()) as { messages?: { Subject: string }[] }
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
    const { rows } = await cliente.query<{ id_billetera: string; saldo_regular: number }>(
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
