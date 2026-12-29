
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
        'favicon.png',
        'icons/icon-192.jpg',
        'icons/icon-512.jpg'
      ]
    })
  ],

  server: {
    host: '0.0.0.0'
  }
})
