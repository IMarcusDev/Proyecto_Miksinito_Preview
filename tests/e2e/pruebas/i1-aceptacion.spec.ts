import { expect, test, type Page } from '@playwright/test'

import {
  codigoDeCorreo,
  nuevoAspirante,
  registrarComprasAnteriores,
  type Aspirante,
} from '../apoyo/stack'

async function sinDesbordeHorizontal(pagina: Page): Promise<void> {
  const desborde = await pagina.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  )
  expect(desborde).toBeLessThanOrEqual(0)
}

async function registrar(pagina: Page, a: Aspirante): Promise<void> {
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

async function activarEIngresar(pagina: Page, a: Aspirante): Promise<void> {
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

test.describe('Iteración 1: aceptación', () => {
  test('PA-01: aspirante de 20 años se registra, activa y recibe 150 promocionales', async ({
    page,
  }) => {
    const aspirante = nuevoAspirante(20)

    await registrar(page, aspirante)
    await activarEIngresar(page, aspirante)

    await expect(page.getByRole('heading', { level: 1 })).toHaveText('Hola, Ana')
    const promocionales = page.locator('.saldo__desglose div').filter({ hasText: 'Promocionales' })
    await expect(promocionales).toContainText('150')
    await sinDesbordeHorizontal(page)
  })

  test('PA-02: aspirante de 17 años rechazado con el motivo', async ({ page }) => {
    await registrar(page, { ...nuevoAspirante(17), cedula: '1723456784', fechaNacimiento: '2009-08-15' })

    await expect(page.getByText('Solo pueden registrarse personas de 18 años o más. (RN-01)')).toBeVisible()
    await expect(page).toHaveURL(/\/registro$/)
  })

  test('PA-02: cédula ya registrada rechazada', async ({ page }) => {
    const primero = nuevoAspirante()
    await registrar(page, primero)
    await expect(page).toHaveURL(/\/verificacion/)

    await registrar(page, { ...nuevoAspirante(), cedula: primero.cedula })

    await expect(page.getByText('Ya existe una cuenta con esta cédula. (RN-03)')).toBeVisible()
  })

  test('PA-03: 12.500 fichas con 1 de 3 compras compra 2.500 → 15.000 y USD 250,00; luego el límite', async ({
    page,
  }) => {
    const aspirante = nuevoAspirante()
    await registrar(page, aspirante)
    await activarEIngresar(page, aspirante)
    await registrarComprasAnteriores(aspirante.correo, [5000, 5000])

    await page.getByRole('link', { name: 'Billetera' }).first().click()
    const confirmar = page.getByRole('button', { name: 'Confirmar compra' })
    await page.getByRole('radio', { name: /2\.500/ }).click()
    await confirmar.click()
    await expect(page.getByText('Compra registrada')).toBeVisible()
    await page.getByRole('button', { name: 'Hacer otra compra' }).click()
    await expect(page.locator('.resumen')).toContainText('12.650 fichas')
    await expect(page.getByRole('progressbar', { name: 'Compras usadas hoy' })).toHaveAttribute(
      'aria-valuetext',
      '1 / 3',
    )

    await page.getByRole('radio', { name: /2\.500/ }).click()
    await confirmar.click()

    const resumen = page.locator('.resumen')
    await expect(resumen).toContainText('Compra registrada')
    await expect(resumen).toContainText('USD 250,00')
    await expect(resumen.locator('div').filter({ hasText: 'Saldo regular' })).toContainText('15.000')

    await page.getByRole('button', { name: 'Hacer otra compra' }).click()
    await confirmar.click()
    await page.getByRole('button', { name: 'Hacer otra compra' }).click()
    await expect(page.getByText('Límite diario alcanzado (RN-09)')).toBeVisible()
    await expect(page.getByText(/00:00 \(hora de Ecuador\)/)).toBeVisible()
    await expect(confirmar).toBeDisabled()
    await sinDesbordeHorizontal(page)
  })

  test('un visitante no puede abrir la billetera', async ({ page }) => {
    await page.goto('/billetera')

    await expect(page).toHaveURL(/\/iniciar-sesion\?redirigir=(%2F|\/)billetera/)
  })
})
