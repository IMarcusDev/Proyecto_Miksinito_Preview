import { expect, test } from '@playwright/test'

import {
  conTiradaDeterminista,
  gastarBonoAnterior,
  ingresarConTotp,
  nuevoAspirante,
  registrarComprasAnteriores,
  registrarYActivarJugador,
  sinDesbordeHorizontal,
} from '../apoyo/stack'

test('PA-06: canje de 5.000 fichas y pausa voluntaria', async ({ page }) => {
  const jugador = nuevoAspirante()
  await registrarYActivarJugador(page, jugador)
  await registrarComprasAnteriores(jugador.correo, [5000, 5000, 5000])
  await page.goto('/billetera/canje')
  await expect(page.getByRole('heading', { name: 'Canjear fichas regulares' })).toBeVisible()
  await page.getByLabel('Fichas para canjear').fill('200')
  await page.getByRole('button', { name: 'Confirmar canje' }).click()
  await expect(page.getByText('Saldo regular restante: 14.800 fichas')).toBeVisible()
  await page.getByRole('button', { name: 'Nuevo canje' }).click()
  await page.getByLabel('Fichas para canjear').fill('5000')
  await page.getByRole('button', { name: 'Confirmar canje' }).click()
  await expect(page.getByRole('heading', { name: 'Comprobante de canje' })).toBeVisible()
  await expect(page.getByText('Valor simulado: USD 500,00')).toBeVisible()
  await expect(page.getByText('Saldo regular restante: 9.800 fichas')).toBeVisible()
  await sinDesbordeHorizontal(page)
  await page.goto('/juego-responsable')
  await page.getByLabel('Fichas regulares apostadas por día').fill('100')
  await page.getByRole('button', { name: 'Guardar límite' }).nth(1).click()
  await expect(page.getByText('0 de 100 fichas regulares hoy')).toBeVisible()
  await page.getByLabel('Confirmo que la pausa no se puede cancelar.').check()
  await page.getByRole('button', { name: 'Activar pausa' }).click()
  await expect(page.getByText(/Tu pausa termina el/)).toBeVisible()
  await sinDesbordeHorizontal(page)
})

test('PA-07: alerta al apostar 1.600 y bloqueo al llegar a 2.000 regulares', async ({ page }) => {
  const jugador = nuevoAspirante()
  await registrarYActivarJugador(page, jugador)
  await registrarComprasAnteriores(jugador.correo, [5000])
  await gastarBonoAnterior(jugador.correo)
  await page.goto('/juegos/tragamonedas')
  await page.getByLabel('Fichas por tirada').fill('400')
  const girar = page.getByRole('button', { name: 'Girar', exact: true })
  await conTiradaDeterminista(async () => {
    for (let tirada = 1; tirada <= 6; tirada++) {
      const respuesta = page.waitForResponse((r) => r.url().endsWith('/api/juegos/apuestas'))
      await girar.click()
      expect((await respuesta).status()).toBe(tirada === 6 ? 422 : 200)
      if (tirada === 4) await expect(page.getByText(/consumiste al menos el 80/)).toBeVisible()
    }
  })
  await page.getByRole('link', { name: 'Ver saldo y canje' }).click()
  await expect(page.getByRole('heading', { name: 'Límite diario alcanzado' })).toBeVisible()
  await sinDesbordeHorizontal(page)
})

test('PA-08: administración por rol con estadísticas, jugadores y configuración', async ({ page }) => {
  await ingresarConTotp(page, 'ADMIN_PRUEBA')
  await expect(page.getByRole('heading', { name: 'Estadísticas', exact: true })).toBeVisible()
  await page.getByLabel('Período').selectOption('7')
  await sinDesbordeHorizontal(page)
  await page.getByRole('link', { name: 'Jugadores', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Jugadores', exact: true })).toBeVisible()
  await sinDesbordeHorizontal(page)
  await page.getByRole('link', { name: 'Juegos', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Configuración de juegos' })).toBeVisible()
  await page.getByText(/Blackjack · Versión/).click()
  await expect(page.getByRole('button', { name: 'Publicar nueva versión' })).toBeVisible()
  await sinDesbordeHorizontal(page)
})

test('PA-09: auditoría, verificación y exportación por rol', async ({ page }) => {
  await ingresarConTotp(page, 'AUDITOR_PRUEBA')
  await expect(page.getByRole('heading', { name: 'Bitácora de auditoría' })).toBeVisible()
  await page.getByRole('button', { name: 'Verificar cadena' }).click()
  await expect(page.getByText(/Cadena íntegra/)).toBeVisible()
  const descarga = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Exportar CSV' }).click()
  expect((await descarga).suggestedFilename()).toBe('auditoria.csv')
  await sinDesbordeHorizontal(page)
})
