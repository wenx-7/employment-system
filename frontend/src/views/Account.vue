<!--
===================================================
账号管理页面
---------------------------------------------------
作用：账号切换、注销、查看个人信息
===================================================
-->
<template>
  <div class="account-page">
    <div class="account-card">
      <div class="account-header">
        <div class="header-left">
          <button class="btn-back me-3" @click="goBack" title="返回">
            <i class="bi bi-arrow-left"></i>
          </button>
          <h3>账号管理</h3>
        </div>
      </div>

      <!-- 当前账号信息 -->
      <div class="current-account">
        <div class="account-avatar">
          {{ userInfo?.real_name?.charAt(0) || 'A' }}
        </div>
        <div class="account-info">
          <h4>{{ userInfo?.real_name || '未知用户' }}</h4>
          <p class="account-username">{{ userInfo?.username || '' }}</p>
          <p class="account-role">
            <span class="badge" :class="getRoleBadge(userInfo?.role)">
              {{ userInfo?.role_display || userInfo?.role || '普通用户' }}
            </span>
          </p>
        </div>
      </div>

      <!-- 账号信息详情 -->
      <div class="account-details">
        <h5 class="section-title">个人信息</h5>
        <div class="detail-row">
          <span class="label">学号/工号：</span>
          <span class="value">{{ userInfo?.username || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">姓名：</span>
          <span class="value">{{ userInfo?.real_name || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">学院：</span>
          <span class="value">{{ userInfo?.college || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">专业：</span>
          <span class="value">{{ userInfo?.major || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">班级：</span>
          <span class="value">{{ userInfo?.class_name || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">电话：</span>
          <span class="value">{{ userInfo?.phone || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">邮箱：</span>
          <span class="value">{{ userInfo?.email || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="label">账号状态：</span>
          <span class="value">
            <span :class="userInfo?.is_active ? 'text-success' : 'text-danger'">
              {{ userInfo?.is_active ? '正常' : '已禁用' }}
            </span>
          </span>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="account-actions">
        <h5 class="section-title">操作</h5>
        
        <div class="action-buttons">
          <button class="btn btn-warning" @click="showPasswordModal = true">
            <i class="bi bi-key"></i> 修改密码
          </button>
          <button class="btn btn-danger" @click="handleLogout">
            <i class="bi bi-box-arrow-right"></i> 退出登录
          </button>
        </div>
      </div>
    </div>

    <!-- 修改密码弹窗 -->
    <div v-if="showPasswordModal" class="modal-overlay" @click="showPasswordModal = false">
      <div class="modal-dialog" @click.stop>
        <div class="modal-content">
          <div class="modal-header">
            <h5>修改密码</h5>
            <button type="button" class="btn-close" @click="showPasswordModal = false"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">原密码</label>
              <input v-model="passwordForm.old_password" type="password" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">新密码</label>
              <input v-model="passwordForm.new_password" type="password" class="form-control" required />
            </div>
            <div v-if="passwordError" class="alert alert-danger py-2">
              {{ passwordError }}
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showPasswordModal = false">取消</button>
            <button type="button" class="btn btn-primary" @click="handleChangePassword" :disabled="passwordLoading">
              {{ passwordLoading ? '处理中...' : '确认修改' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { logout } from '@/api/auth'
import axios from 'axios'

const router = useRouter()
const userStore = useUserStore()
const userInfo = computed(() => userStore.userInfo)

const showPasswordModal = ref(false)
const passwordLoading = ref(false)
const passwordError = ref('')
const passwordForm = ref({
  old_password: '',
  new_password: ''
})

// 获取角色徽章样式
function getRoleBadge(role) {
  const badges = {
    'admin': 'bg-danger',
    'teacher': 'bg-info text-dark',
    'department': 'bg-warning text-dark',
    'counselor': 'bg-primary',
    'student': 'bg-success'
  }
  return badges[role] || 'bg-secondary'
}

// 注销登录
async function handleLogout() {
  if (!confirm('确定要退出登录吗？')) return
  
  try {
    await logout()
    userStore.logout()
    alert('已安全退出')
    router.push('/login')
  } catch (error) {
    console.error('登出失败', error)
    // 即使接口失败，也清除本地状态
    userStore.logout()
    router.push('/login')
  }
}

// 修改密码
async function handleChangePassword() {
  if (!passwordForm.value.old_password || !passwordForm.value.new_password) {
    passwordError.value = '请填写原密码和新密码'
    return
  }
  
  passwordLoading.value = true
  passwordError.value = ''
  
  try {
    const token = userStore.token
    const res = await axios.put(
      'http://localhost:5000/api/auth/password',
      passwordForm.value,
      {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      }
    )
    
    if (res.data.success) {
      alert('密码修改成功，请重新登录')
      showPasswordModal.value = false
      userStore.logout()
      router.push('/login')
    } else {
      passwordError.value = res.data.message || '修改失败'
    }
  } catch (error) {
    console.error('修改密码失败', error)
    passwordError.value = error.response?.data?.message || '修改失败，请重试'
  } finally {
    passwordLoading.value = false
  }
}

// 返回上一页
function goBack() {
  router.back()
}

onMounted(() => {
  if (!userInfo.value) {
    router.push('/login')
  }
})
</script>

<style scoped>
.account-page {
  min-height: 100vh;
  background: radial-gradient(ellipse at 50% 0%, #0a2540 0%, #001020 100%);
  padding: 2rem;
  display: flex;
  justify-content: center;
  align-items: flex-start;
}

.account-card {
  width: 100%;
  max-width: 600px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 2rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.account-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #00bcd4;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.btn-back {
  background: rgba(0, 188, 212, 0.1);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 8px;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #00bcd4;
  font-size: 1.2rem;
}

.btn-back:hover {
  background: rgba(0, 188, 212, 0.2);
  border-color: #00bcd4;
  transform: translateX(-3px);
  box-shadow: 0 4px 12px rgba(0, 188, 212, 0.3);
}

.account-header h3 {
  margin: 0;
  color: #0a2540;
  font-size: 1.5rem;
  font-weight: 700;
}

.current-account {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  margin-bottom: 2rem;
}

.account-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
  color: white;
  font-weight: bold;
}

.account-info h4 {
  margin: 0 0 0.5rem 0;
  color: white;
  font-size: 1.5rem;
}

.account-username {
  margin: 0;
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.9rem;
}

.account-role {
  margin-top: 0.5rem;
}

.account-details {
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.1rem;
  color: #0a2540;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #ddd;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 0.8rem 0;
  border-bottom: 1px solid #f0f0f0;
}

.detail-row .label {
  color: #666;
  font-weight: 500;
}

.detail-row .value {
  color: #333;
  font-weight: 600;
}

.account-actions {
  margin-top: 2rem;
}

.action-section {
  margin-bottom: 1.5rem;
}

.action-label {
  display: block;
  font-weight: 600;
  margin-bottom: 0.8rem;
  color: #0a2540;
}

.quick-accounts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 0.8rem;
}

.btn-account {
  background: #f8f9fa;
  border: 2px solid #dee2e6;
  border-radius: 8px;
  padding: 0.8rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  color: #495057;
  font-weight: 500;
}

.btn-account:hover {
  background: #e9ecef;
  border-color: #adb5bd;
}

.btn-account.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: #667eea;
}

.btn-account i {
  display: block;
  font-size: 1.5rem;
  margin-bottom: 0.3rem;
}

.action-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
}

.action-buttons .btn {
  padding: 0.8rem 1.2rem;
  font-weight: 600;
  border-radius: 8px;
  transition: all 0.3s;
}

.action-buttons .btn i {
  margin-right: 0.5rem;
}

/* 修改密码弹窗 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.modal-dialog {
  background: white;
  border-radius: 12px;
  max-width: 500px;
  width: 90%;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid #dee2e6;
}

.modal-header h5 {
  margin: 0;
  color: #0a2540;
}

.modal-body {
  padding: 1.5rem;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.8rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #dee2e6;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
  padding: 0;
  width: auto;
}

.btn-close:hover {
  color: #000;
}
</style>
