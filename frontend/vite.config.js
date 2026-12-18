import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({mode}) => ({
  resolve: { alias: {
    'cjn-entry': fileURLToPath(new URL(mode === 'demo' ? './src/demo/App.jsx' : './src/App.jsx', import.meta.url))
  }},
  plugins: [react()],
  build: { rollupOptions: { output: { manualChunks(id) {
    if (/\/src\/(manual|answers|guide|trails)\.json$/.test(id)) return "cjn-guide";
  } } } },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: process.env.CJN_API_ORIGIN || 'http://localhost:8000',
        changeOrigin: true,
      },
      '/r': {
        target: process.env.CJN_API_ORIGIN || 'http://localhost:8000',
        changeOrigin: true,
      },
      '/static': {
        target: process.env.CJN_API_ORIGIN || 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
}));