import { fileURLToPath, URL } from 'node:url'

import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

// La SPA solo habla con el API Gateway: en desarrollo, /api se reenvía al gateway.
const destinoApi = process.env.VITE_PROXY_API ?? 'http://localhost:8000'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': { target: destinoApi, changeOrigin: true },
    },
  },
  build: {
    sourcemap: false,
    target: 'es2022',
  },
})
