import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/auth': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/workspaces': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/projects': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/batches': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/tasks': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/queue': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/docs': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/openapi.json': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    },
  },
})
