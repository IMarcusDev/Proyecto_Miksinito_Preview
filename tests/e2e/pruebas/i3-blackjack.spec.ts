import { expect, test } from '@playwright/test'

import { nuevoAspirante, registrarYActivarJugador, sinDesbordeHorizontal } from '../apoyo/stack'

test('Iteración 3: una mano de blackjack completa muestra el saldo', async ({ page }) => {
  await registrarYActivarJugador(page, nuevoAspirante())
  await page.getByRole('link', { name: 'Jugar blackjack' }).click()
  await expect(page.getByRole('heading', { name: 'Blackjack', level: 1 })).toBeVisible()
  await page.getByRole('button', { name: 'Repartir cartas' }).click()
  const turno = page.getByText('Tu turno', { exact: true })
  const final = page.getByText(/^(Blackjack natural|Ganaste la mano|La banca gana|Empate)$/)
  await expect(turno.or(final)).toBeVisible()
  if (await turno.isVisible()) {
    await expect(page.getByRole('img', { name: 'Carta oculta' })).toBeVisible()
    await page.getByRole('button', { name: 'Plantarse' }).click()
  }
  await expect(final).toBeVisible()
  await expect(page.getByText(/Saldo actualizado \d/)).toBeVisible()
  await expect(page.getByRole('img', { name: 'Carta oculta' })).toHaveCount(0)
  await sinDesbordeHorizontal(page)
})
