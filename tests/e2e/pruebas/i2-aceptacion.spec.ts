import { expect, test } from '@playwright/test'

import {
  conTiradaDeterminista,
  gastarBonoAnterior,
  nuevoAspirante,
  registrarComprasAnteriores,
  registrarYActivarJugador,
} from '../apoyo/stack'

test.describe('Iteración 2: aceptación', () => {
  test('PA-04: tres 7 acreditan 2.500 y dejan el saldo en 14.950', async ({ page }) => {
    const jugador = nuevoAspirante()
    await registrarYActivarJugador(page, jugador)
    await registrarComprasAnteriores(jugador.correo, [5000, 5000, 2500])
    await gastarBonoAnterior(jugador.correo)
    await page.getByRole('link', { name: 'Jugar tragamonedas' }).click()
    await expect(page.getByRole('heading', { name: 'Tragamonedas', level: 1 })).toBeVisible()

    await conTiradaDeterminista(async () => {
      await page.getByRole('button', { name: 'Girar' }).click()
      await expect(page.getByText('Ganaste 2.500 fichas')).toBeVisible()
    })

    await expect(page.locator('.resumen')).toContainText('14.950')
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
      page.viewportSize()!.width,
    )
    await page.getByRole('link', { name: 'Billetera' }).first().click()
    const historial = page.getByRole('region', {
      name: 'Historial de movimientos',
    })
    await expect(
      historial
        .getByRole('listitem')
        .filter({ hasText: 'Apuesta' })
        .getByText('−50', { exact: true }),
    ).toBeVisible()
    await expect(
      historial
        .getByRole('listitem')
        .filter({ hasText: 'Premio' })
        .getByText('+2.500', { exact: true }),
    ).toBeVisible()
  })

  test('PA-05: rechaza montos fuera de rango o sin saldo', async ({ page }) => {
    await registrarYActivarJugador(page, nuevoAspirante())
    await page.getByRole('link', { name: 'Jugar tragamonedas' }).click()
    const fichas = page.getByLabel('Fichas por tirada')
    await fichas.fill('501')
    await page.getByRole('button', { name: 'Girar' }).click()
    await expect(page.getByText(/Apuesta entre 10 y 500 fichas/)).toBeVisible()
    await fichas.fill('151')
    await page.getByRole('button', { name: 'Girar' }).click()
    await expect(page.getByText(/Tu saldo es insuficiente/)).toBeVisible()
    await page.getByRole('link', { name: 'Billetera' }).first().click()
    await expect(page.locator('.resumen')).toContainText('150 fichas')
  })
})
