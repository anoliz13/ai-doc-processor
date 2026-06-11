import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
    plugins: [vue()],
    resolve: {
        alias: {
            '@': '/src',
        },
    },
    server: {
        host: '0.0.0.0',
        port: 5173,
        proxy: {
            '/api': {
                target: 'http://api:8000',
                changeOrigin: true,
            },
            '/ws': {
                target: 'ws://api:8000',
                ws: true,
            },
        },
    },
})
