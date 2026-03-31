/**
 * Vite 构建配置
 * 配置开发代理（将/api 请求转发到 Flask 后端）
 */
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  server: {
    port: 3000,
    proxy: {
      // 开发环境：将前端的/api 请求代理到 Flask 后端 5000 端口
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
