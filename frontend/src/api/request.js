/**
 * ===================================================
 * Axios 请求封装
 * ---------------------------------------------------
 * 作用：统一管理 HTTP 请求，自动携带 JWT Token
 * 实现：请求拦截器添加 Token，响应拦截器处理错误
 * 调用：被所有 api/*.js 模块引用
 * ===================================================
 */
import axios from 'axios'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 30000
})

// ===== 请求拦截器：自动在请求头中携带 JWT Token =====
request.interceptors.request.use(config => {
  // 登录请求不携带 token（避免使用过期的 token）
  const isLoginRequest = config.url === '/auth/login' && config.method === 'post'
  
  if (!isLoginRequest) {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
  }
  return config
})

// ===== 响应拦截器：统一处理错误 =====
request.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response) {
      const { status } = error.response
      if (status === 401) {
        // Token 过期，清除登录状态，跳转登录页
        const userStore = useUserStore()
        userStore.logout()
        router.push('/login')
      }
    }
    return Promise.reject(error)
  }
)

export default request
