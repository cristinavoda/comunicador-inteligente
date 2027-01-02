
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { VitePWA } from '@unplugin-pwa/vite'

export default defineConfig({
  plugins: [
    vue(),

    VitePWA({
      registerType: 'autoUpdate',
      manifest: false,
      includeAssets: [
  'icons/favicon.ico',
  'icons/icon-32.png',
  'icons/icon-108.png',
  'icons/icon-162.png',
  'icons/icon-216.png',
  'icons/icon-324.png',
  'icons/icon-432.png'
]
    })
  ],

  server: {
    host: '0.0.0.0'
  }
})
