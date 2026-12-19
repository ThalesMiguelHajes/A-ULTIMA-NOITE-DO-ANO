import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

// base relativo: funciona em qualquer subdiretório do GitHub Pages
// (ex.: https://usuario.github.io/REPOSITORIO/) e também na raiz.
export default defineConfig({
  base: './',
  plugins: [react()],
  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 1200,
  },
  test: {
    environment: 'jsdom',
    include: ['tests/**/*.test.ts', 'tests/**/*.test.tsx'],
  },
});
