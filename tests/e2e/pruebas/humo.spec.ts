import { expect, test, type Page } from '@playwright/test'

/** CP-R07 (base): ninguna pantalla se desborda horizontalmente. */
async function sinDesbordeHorizontal(pagina: Page): Promise<void> {
  const desborde = await pagina.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  )
  expect(desborde).toBeLessThanOrEqual(0)
}

test.describe('Iteración 0: humo del stack', () => {
  test('la pantalla de estado muestra los ocho servicios operativos', async ({ page }) => {
    await page.goto('/estado')

    await expect(page).toHaveTitle('Estado del sistema · Casino Virtual')
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(
      'Todos los servicios responden',
    )
    const filas = page.locator('[data-servicio]')
    await expect(filas).toHaveCount(8)
    await expect(filas.getByText('Operativo')).toHaveCount(8)
    await expect(page.locator('[data-servicio="ms-usuarios"]')).toContainText('Conectada')
    await sinDesbordeHorizontal(page)
  })

  test('una dirección desconocida muestra el 404 y permite volver', async ({ page }) => {
    await page.goto('/mesa/inexistente')

    await expect(page.getByRole('heading', { level: 1 })).toHaveText('Esta mesa no existe')
    await sinDesbordeHorizontal(page)

    await page.getByRole('link', { name: 'Volver al inicio' }).click()
    // La raíz lleva al visitante al inicio de sesión (desde la I1).
    await expect(page).toHaveURL(/\/iniciar-sesion$/)
  })

  test('el contenido es accesible con teclado desde el enlace de salto', async ({ page }) => {
    await page.goto('/estado')
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
    await page.keyboard.press('Tab')

    const salto = page.getByRole('link', { name: 'Saltar al contenido' })
    await expect(salto).toBeFocused()
    await salto.press('Enter')
    await expect(page.locator('#contenido')).toBeFocused()
  })
})
