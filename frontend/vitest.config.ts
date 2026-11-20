import { fileURLToPath } from 'node:url'

import { configDefaults, defineConfig, mergeConfig } from 'vitest/config'

import viteConfig from './vite.config.ts'

export default mergeConfig(
  viteConfig,
  defineConfig({
    test: {
      environment: 'jsdom',
      setupFiles: ['./vitest.setup.ts'],
      exclude: [...configDefaults.exclude, 'e2e/**'],
      root: fileURLToPath(new URL('./', import.meta.url)),
      reporters: process.env.CI ? ['default', 'junit'] : ['default'],
      outputFile: { junit: 'reportes/junit.xml' },
      coverage: {
        provider: 'v8',
        include: ['src/**/*.{ts,vue}'],
        exclude: ['src/**/__tests__/**', 'src/main.ts', 'src/**/*.d.ts'],
        reporter: ['text-summary', 'lcov', 'cobertura'],
        reportsDirectory: 'coverage',
        thresholds: { lines: 70, statements: 70, functions: 70, branches: 70 },
      },
    },
  }),
)
