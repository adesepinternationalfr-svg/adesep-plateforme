import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['logo.png', 'logo.svg'],
      manifest: {
        name: 'AIMS — ADESEP International Management System',
        short_name: 'AIMS ADESEP',
        description: 'Système de gestion interne d\'ADESEP INTERNATIONAL',
        lang: 'fr',
        start_url: '/#/app',
        display: 'standalone',
        background_color: '#ffffff',
        theme_color: '#0b5c8e',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' }
        ]
      },
      workbox: {
        // seule l'interface est mise en cache ; les données (Supabase) ne le sont jamais
        globPatterns: ['**/*.{js,css,html,png,svg}'],
        maximumFileSizeToCacheInBytes: 4 * 1024 * 1024,
        runtimeCaching: [{ urlPattern: ({ url }) => url.hostname.endsWith('supabase.co'), handler: 'NetworkOnly' }]
      }
    })
  ],
  test: { environment: 'node' }
} as any)
