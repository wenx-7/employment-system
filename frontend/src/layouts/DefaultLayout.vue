<!--
===================================================
默认布局组件
---------------------------------------------------
作用：包含顶部导航栏和侧边栏，包裹内容区域
调用：除 Login 和 Dashboard 外的所有页面使用此布局
===================================================
-->
<template>
  <div class="layout-wrapper">
    <!-- 顶部导航 -->
    <nav class="navbar navbar-dark fixed-top" style="background: #0a1628; height: 56px;">
      <div class="container-fluid">
        <span class="navbar-brand"> 楚雄师范学院就业管理系统</span>
        <div class="d-flex align-items-center text-light">
          <span class="me-3">{{ userName }} ({{ userRole }})</span>
          <button class="btn btn-outline-light btn-sm" @click="handleLogout">
            退出
          </button>
        </div>
      </div>
    </nav>

    <!-- 占位 div，防止内容被固定导航栏遮挡 -->
    <div style="height: 56px;"></div>

    <div class="d-flex" style="min-height: calc(100vh - 56px);">
      <!-- 侧边栏 -->
      <aside class="sidebar" style="width: 220px; background: #0d1f3c; position: sticky; top: 0; height: calc(100vh - 56px); overflow-y: auto;">
        <ul class="nav flex-column p-2">
          <li v-for="item in menuItems" :key="item.path" class="nav-item">
            <router-link
              :to="item.path"
              class="nav-link text-light"
              active-class="active-link"
            >
              {{ item.icon }} {{ item.label }}
            </router-link>
          </li>
        </ul>
      </aside>

      <!-- 内容区域 -->
      <main class="flex-grow-1 p-4" style="background: #f0f2f5; overflow-y: auto;">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const userName = computed(() => userStore.userName)
const userRole = computed(() => userStore.userInfo?.role_display || '')

// 根据角色动态生成菜单
const menuItems = computed(() => {
  const role = userStore.userRole
  const common = [
    { path: '/dashboard', label: '数据大屏', icon: '' },
    { path: '/ai/assistant', label: 'AI 分析', icon: '' },
  ]
  const roleMenus = {
    student: [
      { path: '/student/info', label: '就业信息录入', icon: '' },
      { path: '/student/status', label: '审核进度', icon: '' },
    ],
    counselor: [
      { path: '/counselor/review', label: '初审管理', icon: '' },
      { path: '/counselor/stats', label: '班级统计', icon: '' },
    ],
    teacher: [
      { path: '/teacher/college-stats', label: '各学院对比', icon: '' },
    ],
    department: [
      { path: '/department/review', label: '终审管理', icon: '' },
      { path: '/department/stats', label: '院系统计', icon: '' },
    ],
    admin: [
      { path: '/admin/users', label: '用户管理', icon: '' },
      { path: '/admin/logs', label: '操作日志', icon: '' },
      { path: '/admin/config', label: '系统配置', icon: '' },
      { path: '/admin/import', label: '数据导入', icon: '' },
      { path: '/admin/backup', label: '备份恢复', icon: '' },
      { path: '/admin/system-monitor', label: '系统监控', icon: '' },
    ]
  }
  return [...common, ...(roleMenus[role] || [])]
})

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.active-link {
  background: rgba(0, 188, 212, 0.2) !important;
  border-left: 3px solid #00bcd4;
}
</style>
