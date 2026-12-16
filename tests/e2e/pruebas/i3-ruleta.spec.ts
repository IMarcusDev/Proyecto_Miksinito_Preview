import { expect, test } from '@playwright/test'

import { nuevoAspirante, registrarYActivarJugador, sinDesbordeHorizontal } from '../apoyo/stack'

test('Iteración 3: la ruleta liquida varias selecciones y actualiza el saldo', async ({ page }) => {
  await registrarYActivarJugador(page, nuevoAspirante())
  await page.getByRole('link', { name: 'Jugar ruleta' }).click()
  await expect(page.getByRole('heading', { name: 'Ruleta europea', level: 1 })).toBeVisible()
  await page.getByRole('button', { name: 'Pleno 17', exact: true }).click()
  await page.getByLabel('Fichas por selección').fill('50')
  await page.getByRole('button', { name: 'Negro', exact: true }).click()
  await expect(page.getByText('Total 75 fichas')).toBeVisible()
  await page.getByRole('button', { name: 'Girar ruleta' }).click()
  await expect(page.getByRole('heading', { name: /Salió \d+ (verde|rojo|negro)/ })).toBeVisible()
  await expect(page.getByText(/Saldo actualizado \d/)).toBeVisible()
  await expect(page.getByText(/Pleno 17 · 25 apostadas · \d+ pagadas/)).toBeVisible()
  await expect(page.getByText(/Negro · 50 apostadas · \d+ pagadas/)).toBeVisible()
  await sinDesbordeHorizontal(page)
})
