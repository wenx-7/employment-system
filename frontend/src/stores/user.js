/**
 * ===================================================
 * 用户状态管理（Pinia）
 * ---------------------------------------------------
 * 作用：全局存储当前登录用户信息和 JWT Token
 * 实现：持久化到 localStorage，页面刷新不丢失
 * 调用：Login.vue 登录时写入，Navbar.vue 读取展示
 * ===================================================
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  // ===== 状态 =====
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))

  // ===== 计算属性 =====
  const isLoggedIn = computed(() => !!token.value)
  const userRole = computed(() => userInfo.value?.role || '')
  const userName = computed(() => userInfo.value?.real_name || '')

  // ===== 登录：保存 Token 和用户信息 =====
  function setLogin(data) {
    token.value = data.token
    userInfo.value = data.user
    localStorage.setItem('token', data.token)
    localStorage.setItem('userInfo', JSON.stringify(data.user))
  }

  // ===== 登出：清除所有状态 =====
  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  return {
    token, userInfo, isLoggedIn, userRole, userName,
    setLogin, logout
  }
})
