<template>
  <div class="dashboard-layout">
    <el-container>
      <!-- 侧边栏 -->
      <el-aside width="200px" class="sidebar">
        <el-menu
          :default-active="activeMenu"
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#409EFF"
          router
        >
          <el-menu-item index="/dashboard">
            <el-icon><DataAnalysis /></el-icon>
            <span>数据大屏</span>
          </el-menu-item>
          
          <!-- 学生菜单 -->
          <template v-if="userRole === 'student'">
            <el-menu-item index="/student/info-form">
              <el-icon><Edit /></el-icon>
              <span>信息录入</span>
            </el-menu-item>
            <el-menu-item index="/student/my-status">
              <el-icon><Search /></el-icon>
              <span>进度查询</span>
            </el-menu-item>
          </template>
          
          <!-- 辅导员菜单 -->
          <template v-if="userRole === 'counselor'">
            <el-menu-item index="/counselor/review-list">
              <el-icon><DocumentChecked /></el-icon>
              <span>初审列表</span>
            </el-menu-item>
          </template>
          
          <!-- 院系管理员菜单 -->
          <template v-if="userRole === 'department'">
            <el-menu-item index="/department/final-review">
              <el-icon><DocumentChecked /></el-icon>
              <span>终审页面</span>
            </el-menu-item>
            <el-menu-item index="/department/college-stats">
              <el-icon><DataLine /></el-icon>
              <span>院系统计</span>
            </el-menu-item>
          </template>
          
          <!-- 管理员菜单 -->
          <template v-if="userRole === 'admin'">
            <el-menu-item index="/admin/user-manage">
              <el-icon><User /></el-icon>
              <span>用户管理</span>
            </el-menu-item>
            <el-menu-item index="/admin/system-config">
              <el-icon><Setting /></el-icon>
              <span>系统配置</span>
            </el-menu-item>
            <el-menu-item index="/admin/operation-log">
              <el-icon><Document /></el-icon>
              <span>操作日志</span>
            </el-menu-item>
          </template>
          
          <!-- AI 分析菜单（所有角色可见） -->
          <el-menu-item index="/ai/assistant">
            <el-icon><ChatDotRound /></el-icon>
            <span>AI 分析</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <!-- 主内容区 -->
      <el-container>
        <el-header class="header">
          <div class="header-left">
            <h2>{{ pageTitle }}</h2>
          </div>
          
          <div class="header-right">
            <span>{{ userStore.userInfo.real_name }}</span>
            <el-dropdown @command="handleCommand">
              <el-icon><User /></el-icon>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="logout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>
        
        <el-main class="main-content">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const userRole = computed(() => userStore.userInfo.role)
const activeMenu = computed(() => route.path)
const pageTitle = computed(() => route.meta.title || '')

const handleCommand = async (command) => {
  if (command === 'logout') {
    await ElMessageBox.confirm('确认要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.dashboard-layout {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
}

.header {
  background-color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header h2 {
  font-size: 18px;
  color: #333;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.main-content {
  background-color: #f5f7fa;
  padding: 20px;
}
</style>
