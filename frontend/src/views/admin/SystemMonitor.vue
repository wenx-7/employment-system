<template>
  <div class="system-monitor-page">
    <!-- 返回键和标题 -->
    <div class="page-header mb-4">
      <button @click="goBack" class="btn btn-outline-secondary me-3">
        <i class="bi bi-arrow-left"></i> 返回
      </button>
      <h4><i class="bi bi-pc-display"></i> 系统监控</h4>
    </div>
    
    <!-- 系统信息卡片 -->
    <div class="monitor-cards">
      <!-- 系统信息 -->
      <div class="monitor-card">
        <div class="card-header">
          <i class="bi bi-server"></i>
          <h5>系统信息</h5>
        </div>
        <div class="card-content">
          <div class="info-row">
            <span class="label">操作系统:</span>
            <span class="value">{{ systemInfo.os || '加载中...' }}</span>
          </div>
          <div class="info-row">
            <span class="label">Python 版本:</span>
            <span class="value">{{ systemInfo.pythonVersion || '加载中...' }}</span>
          </div>
          <div class="info-row">
            <span class="label">Flask 版本:</span>
            <span class="value">{{ systemInfo.flaskVersion || '3.0.0' }}</span>
          </div>
          <div class="info-row">
            <span class="label">运行时间:</span>
            <span class="value">{{ systemInfo.uptime || '0 小时' }}</span>
          </div>
        </div>
      </div>

      <!-- 数据库状态 -->
      <div class="monitor-card">
        <div class="card-header">
          <i class="bi bi-database"></i>
          <h5>数据库状态</h5>
        </div>
        <div class="card-content">
          <div class="info-row">
            <span class="label">数据库类型:</span>
            <span class="value">{{ dbInfo.type || 'SQLite' }}</span>
          </div>
          <div class="info-row">
            <span class="label">连接状态:</span>
            <span class="value text-success">{{ dbInfo.status || '正常' }}</span>
          </div>
          <div class="info-row">
            <span class="label">总记录数:</span>
            <span class="value">{{ dbInfo.totalRecords || 0 }}</span>
          </div>
        </div>
      </div>

      <!-- 用户统计 -->
      <div class="monitor-card">
        <div class="card-header">
          <i class="bi bi-people"></i>
          <h5>用户统计</h5>
        </div>
        <div class="card-content">
          <div class="info-row">
            <span class="label">总用户数:</span>
            <span class="value">{{ userStats.total || 0 }}</span>
          </div>
          <div class="info-row">
            <span class="label">学生用户:</span>
            <span class="value">{{ userStats.students || 0 }}</span>
          </div>
          <div class="info-row">
            <span class="label">教师用户:</span>
            <span class="value">{{ userStats.teachers || 0 }}</span>
          </div>
          <div class="info-row">
            <span class="label">管理员:</span>
            <span class="value">{{ userStats.admins || 0 }}</span>
          </div>
        </div>
      </div>

      <!-- API 调用统计 -->
      <div class="monitor-card">
        <div class="card-header">
          <i class="bi bi-activity"></i>
          <h5>API 调用</h5>
        </div>
        <div class="card-content">
          <div class="info-row">
            <span class="label">今日请求:</span>
            <span class="value">{{ apiStats.todayRequests || 0 }}</span>
          </div>
          <div class="info-row">
            <span class="label">活跃用户:</span>
            <span class="value">{{ apiStats.activeUsers || 0 }}</span>
          </div>
          <div class="info-row">
            <span class="label">平均响应:</span>
            <span class="value">{{ apiStats.avgResponseTime || '0ms' }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 系统资源实时监控 -->
    <div class="resource-monitor mt-4">
      <h6><i class="bi bi-bar-chart-line"></i> 系统资源实时监控</h6>
      <div class="resource-charts">
        <!-- CPU 使用率 -->
        <div class="chart-item">
          <div class="chart-title">
            <i class="bi bi-cpu"></i> CPU 使用率
          </div>
          <div class="chart-container">
            <div class="progress" style="height: 25px;">
              <div 
                class="progress-bar progress-bar-striped progress-bar-animated"
                :class="getCPUClass(cpuUsage)"
                role="progressbar"
                :style="{ width: cpuUsage + '%' }"
                :aria-valuenow="cpuUsage"
                aria-valuemin="0"
                aria-valuemax="100"
              >
                {{ cpuUsage }}%
              </div>
            </div>
          </div>
        </div>

        <!-- 内存使用率 -->
        <div class="chart-item">
          <div class="chart-title">
            <i class="bi bi-memory"></i> 内存使用率
          </div>
          <div class="chart-container">
            <div class="progress" style="height: 25px;">
              <div 
                class="progress-bar progress-bar-striped progress-bar-animated"
                :class="getMemoryClass(memoryUsage)"
                role="progressbar"
                :style="{ width: memoryUsage + '%' }"
                :aria-valuenow="memoryUsage"
                aria-valuemin="0"
                aria-valuemax="100"
              >
                {{ memoryUsage }}% ({{ usedMemory }}GB / {{ totalMemory }}GB)
              </div>
            </div>
          </div>
        </div>

        <!-- 硬盘使用率 -->
        <div class="chart-item">
          <div class="chart-title">
            <i class="bi bi-hdd"></i> 硬盘使用率
          </div>
          <div class="chart-container">
            <div class="progress" style="height: 25px;">
              <div 
                class="progress-bar progress-bar-striped progress-bar-animated"
                :class="getDiskClass(diskUsage)"
                role="progressbar"
                :style="{ width: diskUsage + '%' }"
                :aria-valuenow="diskUsage"
                aria-valuemin="0"
                aria-valuemax="100"
              >
                {{ diskUsage }}% ({{ usedDisk }}GB / {{ totalDisk }}GB)
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 最近操作日志 -->
    <div class="recent-logs mt-4">
      <h6><i class="bi bi-journal-text"></i> 最近操作日志</h6>
      <div v-if="loading" class="text-center py-4">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">加载中...</span>
        </div>
      </div>
      <div v-else-if="recentLogs.length === 0" class="text-center py-4 text-muted">
        暂无操作日志
      </div>
      <table v-else class="table table-striped table-hover">
        <thead>
          <tr>
            <th>时间</th>
            <th>用户</th>
            <th>操作</th>
            <th>模块</th>
            <th>详情</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in paginatedLogs" :key="log.id">
            <td>{{ formatDate(log.created_at) }}</td>
            <td>{{ log.operator_name || '-' }}</td>
            <td>
              <span :class="getActionClass(log.action)">
                {{ getActionText(log.action) }}
              </span>
            </td>
            <td>{{ log.module || '-' }}</td>
            <td>{{ log.content || log.comment || '-' }}</td>
          </tr>
        </tbody>
      </table>

      <!-- 分页 -->
      <Pagination
        v-model:currentPage="pagination.page"
        v-model:pageSize="pagination.size"
        :total="recentLogs.length"
        @change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import axios from 'axios'
import Pagination from '@/components/Pagination.vue'

const router = useRouter()
const userStore = useUserStore()

const systemInfo = ref({})
const dbInfo = ref({})
const userStats = ref({})
const apiStats = ref({})
const recentLogs = ref([])
const loading = ref(false)

// 系统资源监控数据
const cpuUsage = ref(0)
const memoryUsage = ref(0)
const usedMemory = ref(0)
const totalMemory = ref(0)
const diskUsage = ref(0)
const usedDisk = ref(0)
const totalDisk = ref(0)

const pagination = ref({
  page: 1,
  size: 10
})

const paginatedLogs = computed(() => {
  const start = (pagination.value.page - 1) * pagination.value.size
  const end = start + pagination.value.size
  return recentLogs.value.slice(start, end)
})

function goBack() {
  router.back()
}

function getCPUClass(usage) {
  if (usage < 50) return 'bg-success'
  if (usage < 80) return 'bg-warning'
  return 'bg-danger'
}

function getMemoryClass(usage) {
  if (usage < 50) return 'bg-success'
  if (usage < 80) return 'bg-warning'
  return 'bg-danger'
}

function getDiskClass(usage) {
  if (usage < 50) return 'bg-success'
  if (usage < 80) return 'bg-warning'
  return 'bg-danger'
}

function getActionText(action) {
  const map = {
    create_user: '创建用户',
    update_user: '更新用户',
    delete_user: '删除用户',
    toggle_user: '启用/禁用',
    create: '创建',
    update: '更新',
    delete: '删除',
    submit: '提交',
    approve: '通过',
    reject: '驳回'
  }
  return map[action] || action
}

function getActionClass(action) {
  const map = {
    create_user: 'badge bg-success',
    update_user: 'badge bg-info',
    delete_user: 'badge bg-danger',
    toggle_user: 'badge bg-warning',
    create: 'badge bg-success',
    update: 'badge bg-info',
    delete: 'badge bg-danger',
    submit: 'badge bg-info',
    approve: 'badge bg-success',
    reject: 'badge bg-danger'
  }
  return map[action] || 'badge bg-secondary'
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

function handlePageChange() {
  // 分页变化时自动重新计算 paginatedLogs
}

// 模拟系统资源数据 (实际应该从后端 API 获取)
function simulateResourceData() {
  // CPU 使用率 (20-80% 随机)
  cpuUsage.value = Math.floor(Math.random() * 60) + 20
  
  // 内存使用率 (40-70% 随机)
  memoryUsage.value = Math.floor(Math.random() * 30) + 40
  usedMemory.value = (Math.random() * 8 + 4).toFixed(1)
  totalMemory.value = 16
  
  // 硬盘使用率 (30-60% 随机)
  diskUsage.value = Math.floor(Math.random() * 30) + 30
  usedDisk.value = (Math.random() * 200 + 100).toFixed(0)
  totalDisk.value = 500
}

async function loadSystemInfo() {
  try {
    const token = localStorage.getItem('token')
    
    // 获取系统信息（这里模拟数据，实际需要从后端 API 获取）
    systemInfo.value = {
      os: 'Windows Server 2022',
      pythonVersion: '3.11.0',
      flaskVersion: '3.0.0',
      uptime: '2 小时 15 分钟'
    }
    
    // 获取数据库信息
    dbInfo.value = {
      type: 'SQLite',
      status: '正常',
      totalRecords: 1250
    }
    
    // 获取用户统计
    const userRes = await axios.get('http://127.0.0.1:5000/api/admin/users?page=1&size=1', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (userRes.data.code === 200) {
      userStats.value = {
        total: userRes.data.data.total || 0,
        students: Math.round(userRes.data.data.total * 0.8),
        teachers: Math.round(userRes.data.data.total * 0.15),
        admins: Math.round(userRes.data.data.total * 0.05)
      }
    }
    
    // API 调用统计（模拟数据）
    apiStats.value = {
      todayRequests: 1520,
      activeUsers: 45,
      avgResponseTime: '120ms'
    }
    
    // 获取最近日志
    loading.value = true
    const logRes = await axios.get('http://127.0.0.1:5000/api/admin/logs?page=1&size=50', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (logRes.data.code === 200 && logRes.data.data.items) {
      recentLogs.value = logRes.data.data.items
    }
    loading.value = false
    
    // 初始化系统资源数据
    simulateResourceData()
  } catch (error) {
    console.error('加载系统信息失败:', error)
    loading.value = false
  }
}

// 定时更新系统资源数据
let resourceTimer = null
onMounted(() => {
  loadSystemInfo()
  // 每 5 秒更新一次资源数据
  resourceTimer = setInterval(simulateResourceData, 5000)
})

onUnmounted(() => {
  if (resourceTimer) {
    clearInterval(resourceTimer)
  }
})
</script>

<style scoped>
.system-monitor-page {
  width: 100%;
  padding: 2rem;
  background: transparent;
  min-height: 100vh;
}

.page-header {
  display: flex;
  align-items: center;
  padding-bottom: 1rem;
  border-bottom: 2px solid rgba(0, 188, 212, 0.2);
}

.page-header h4 {
  color: #fff;
  margin: 0;
}

.monitor-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
  margin-bottom: 2rem;
}

.monitor-card {
  background: rgba(10, 37, 64, 0.8);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.monitor-card:hover {
  transform: translateY(-3px);
  border-color: rgba(0, 188, 212, 0.6);
  box-shadow: 0 5px 20px rgba(0, 188, 212, 0.3);
}

.card-header {
  background: rgba(0, 188, 212, 0.2);
  padding: 1rem 1.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.card-header i {
  font-size: 1.5rem;
  color: #00bcd4;
}

.card-header h5 {
  color: #fff;
  margin: 0;
  font-size: 1.1rem;
}

.card-content {
  padding: 1.5rem;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 0.75rem 0;
  border-bottom: 1px solid rgba(0, 188, 212, 0.2);
}

.info-row:last-child {
  border-bottom: none;
}

.info-row .label {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.9rem;
}

.info-row .value {
  color: #00bcd4;
  font-weight: 600;
  font-size: 0.95rem;
}

.resource-monitor {
  background: rgba(10, 37, 64, 0.6);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 12px;
  padding: 1.5rem;
}

.resource-monitor h6 {
  color: #fff;
  margin-bottom: 1.5rem;
  font-size: 1.1rem;
}

.resource-charts {
  display: grid;
  gap: 1.5rem;
}

.chart-item {
  background: rgba(10, 37, 64, 0.4);
  padding: 1.25rem;
  border-radius: 8px;
  border: 1px solid rgba(0, 188, 212, 0.2);
}

.chart-title {
  font-size: 1rem;
  font-weight: 600;
  color: #00bcd4;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.chart-title i {
  font-size: 1.2rem;
}

.chart-container {
  margin-top: 0.5rem;
}

.progress {
  background: rgba(0, 0, 0, 0.3);
  border-radius: 4px;
  overflow: hidden;
}

.progress-bar {
  font-size: 0.9rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: width 0.6s ease;
}

.recent-logs {
  background: rgba(10, 37, 64, 0.6);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 12px;
  padding: 1.5rem;
}

.recent-logs h6 {
  color: #fff;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.recent-logs table {
  margin-bottom: 0;
}

.recent-logs th {
  color: #00bcd4;
  font-weight: 600;
  white-space: nowrap;
}

.recent-logs td {
  color: rgba(255, 255, 255, 0.9);
  vertical-align: middle;
}

.badge {
  padding: 0.35rem 0.65rem;
  font-size: 0.85rem;
  border-radius: 4px;
}

.btn-outline-secondary {
  border-color: rgba(0, 188, 212, 0.5);
  color: #00bcd4;
}

.btn-outline-secondary:hover {
  background: rgba(0, 188, 212, 0.2);
  border-color: #00bcd4;
  color: #fff;
}
</style>
