<!--
===================================================
登录页面
---------------------------------------------------
作用：用户登录/注册入口
实现：表单验证 + 调用 API + 存储 Token + 跳转首页
===================================================
-->
<template>
  <div class="login-page">
    <div class="login-card">
      <h3 class="text-center mb-4"> 楚雄师范学院</h3>
      <h5 class="text-center mb-4" style="color: #00bcd4;">毕业生就业信息管理系统
      </h5>

      <!-- 登录/注册切换 -->
      <ul class="nav nav-tabs mb-3">
        <li class="nav-item">
          <a class="nav-link" :class="{ active: !isRegister }"
             @click="isRegister = false" href="#">登录</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: isRegister }"
             @click="isRegister = true" href="#">注册</a>
        </li>
      </ul>

      <form @submit.prevent="handleSubmit">
        <div class="mb-3">
          <label class="form-label">账号（学号/工号）</label>
          <input v-model="form.username" class="form-control"
                 placeholder="请输入账号" required />
        </div>
        <div class="mb-3">
          <label class="form-label">密码</label>
          <input v-model="form.password" type="password"
                 class="form-control" placeholder="请输入密码" required />
        </div>

        <!-- 注册时额外字段 -->
        <template v-if="isRegister">
          <div class="mb-3">
            <label class="form-label">姓名</label>
            <input v-model="form.real_name" class="form-control"
                   placeholder="请输入真实姓名" required />
          </div>
          <div class="mb-3">
            <label class="form-label">学院</label>
            <select v-model="form.college" class="form-select">
              <option value="">请选择学院</option>
              <option>数学与计算机科学学院</option>
              <option>教育学院</option>
              <option>人文学院</option>
              <option>化学与生命科学学院</option>
              <option>经济与管理学院</option>
              <option>美术与艺术设计学院</option>
              <option>体育学院</option>
              <option>音乐学院</option>
              <option>外国语学院</option>
              <option>地理科学与旅游管理学院</option>
              <option>物理与电子科学学院</option>
              <option>政治与公共管理学院</option>
            </select>
          </div>
          <div class="mb-3">
            <label class="form-label">专业</label>
            <input v-model="form.major" class="form-control"
                   placeholder="请输入专业" />
          </div>
        </template>

        <div v-if="errorMsg" class="alert alert-danger py-2">
          {{ errorMsg }}
        </div>

        <button type="submit" class="btn btn-primary w-100"
                :disabled="loading">
          {{ loading ? '处理中...' : (isRegister ? '注 册' : '登 录') }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { login, register } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const isRegister = ref(false)
const loading = ref(false)
const errorMsg = ref('')

const form = reactive({
  username: '',
  password: '',
  real_name: '',
  college: '',
  major: ''
})

async function handleSubmit() {
  loading.value = true
  errorMsg.value = ''
  try {
    if (isRegister.value) {
      // 注册流程
      const res = await register(form)
      if (res.success) {
        alert('注册成功，请登录')
        isRegister.value = false
      } else {
        errorMsg.value = res.message
      }
    } else {
      // 登录流程 - 去除用户名和密码的首尾空格
      const res = await login({
        username: form.username.trim(),
        password: form.password
      })
      if (res.success) {
        userStore.setLogin(res.data)
        router.push('/dashboard')
      } else {
        errorMsg.value = res.message
      }
    }
  } catch (e) {
    errorMsg.value = '网络错误，请稍后重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(ellipse at center, #0a2540 0%, #001020 100%);
}
.login-card {
  width: 420px;
  padding: 2.5rem;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}
</style>
