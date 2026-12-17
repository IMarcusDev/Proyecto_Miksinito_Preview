import { defineConfig, devices } from '@playwright/test'

/**
 * Pruebas E2E de interfaz (PA-01 a PA-09 a medida que avanzan las iteraciones).
 * Por defecto apuntan al stack de pruebas detrás de Caddy (HTTPS con certificado local).
 *   URL_BASE=http://localhost:5173 npx playwright test   → contra el servidor de Vite
 */
export default defineConfig({
  testDir: './pruebas',
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI
    ? [['list'], ['html', { open: 'never' }], ['junit', { outputFile: 'reportes/junit.xml' }]]
    : [['list']],
  use: {
    baseURL: process.env.URL_BASE ?? 'https://localhost',
    ignoreHTTPSErrors: true,
    locale: 'es-EC',
    timezoneId: 'America/Guayaquil',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chrome-360',
      use: { ...devices['Desktop Chrome'], viewport: { width: 360, height: 800 } },
    },
    {
      name: 'chrome-1366',
      use: { ...devices['Desktop Chrome'], viewport: { width: 1366, height: 768 } },
    },
    {
      name: 'chrome-1920',
      testMatch: '**/i4-aceptacion.spec.ts',
      use: { ...devices['Desktop Chrome'], viewport: { width: 1920, height: 1080 } },
    },
  ],
})
