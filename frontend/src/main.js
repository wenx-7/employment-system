/**
 * ===================================================
 * Vue3 应用入口
 * ---------------------------------------------------
 * 作用：创建 Vue 实例，挂载路由、状态管理、全局样式
 * ===================================================
 */
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'

// 全局样式
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'
import 'animate.css'

const app = createApp(App)
app.use(createPinia())  // Pinia 状态管理（存储用户登录信息）
app.use(router)          // Vue Router 路由
app.mount('#app')
