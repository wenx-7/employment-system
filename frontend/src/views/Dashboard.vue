<!--
===================================================
数据可视化大屏
---------------------------------------------------
作用：以冷蓝色科技风格展示全校就业数据
实现：- 左侧：中国地图（省份分布）+ 行业分布柱状图
      - 中间：就业率仪表盘 + 签约情况 + 薪资分布 + 趋势折线图
      - 右侧：AI 分析卡片 + 平均待遇 + 专业匹配度
调用：chart.js API 获取数据 + 传递给各 ECharts 子组件
===================================================
-->
<template>
  <div class="dashboard">
    <!-- 标题栏 -->
    <header class="dash-header">
      <h2> 楚雄师范学院毕业生就业数据大屏</h2>
      <div class="header-actions">
        <span class="text-info me-3">{{ userName }} ({{ userRoleName }})</span>
        <button class="btn btn-sm btn-outline-info me-2" @click="goToAccount">
          <i class="bi bi-person-circle"></i> 账号
        </button>
        <button class="btn btn-sm btn-outline-info" @click="refreshData">
          <i class="bi bi-arrow-clockwise"></i> 刷新
        </button>
        <button class="btn btn-sm btn-outline-light ms-2" @click="goToManagement">
          管理面板
        </button>
      </div>
    </header>

    <!-- 主体内容：三列布局 -->
    <div class="dash-body" v-if="loaded">
      <!-- 管理员特殊视图：系统配置 -->
      <div v-if="userRole === 'admin'" class="admin-view">
        <div class="admin-dashboard">
          <h3><i class="bi bi-gear-wide-connected"></i> 系统管理控制台</h3>
          <p class="text-center text-info mb-4">管理员专注于系统运维，不显示就业统计数据</p>
          <div class="admin-cards">
            <div class="admin-card" @click="$router.push('/admin/users')">
              <i class="bi bi-people"></i>
              <h5>用户管理</h5>
              <p>管理系统所有用户账号</p>
            </div>
            <div class="admin-card" @click="$router.push('/admin/logs')">
              <i class="bi bi-journal-text"></i>
              <h5>操作日志</h5>
              <p>查看系统操作记录</p>
            </div>
            <div class="admin-card" @click="$router.push('/admin/config')">
              <i class="bi bi-sliders"></i>
              <h5>系统配置</h5>
              <p>配置系统参数</p>
            </div>
            <div class="admin-card" @click="$router.push('/admin/import')">
              <i class="bi bi-file-earmark-arrow-up"></i>
              <h5>数据导入</h5>
              <p>批量导入学生数据</p>
            </div>
            <div class="admin-card" @click="$router.push('/admin/backup')">
              <i class="bi bi-cloud-arrow-up"></i>
              <h5>备份恢复</h5>
              <p>数据备份与恢复</p>
            </div>
            <div class="admin-card" @click="$router.push('/admin/system-monitor')">
              <i class="bi bi-activity"></i>
              <h5>系统监控</h5>
              <p>实时监控系统状态</p>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 教师（就业办）特殊视图：各学院对比 -->
      <div v-else-if="userRole === 'teacher'" class="teacher-view">
        <div class="teacher-dashboard">
          <!-- 标题栏 -->
          <div class="teacher-header">
            <div class="header-left">
              <h3><i class="bi bi-bar-chart-line-fill"></i> 全校及各学院毕业生就业综合数据大屏</h3>
            </div>
            <div class="header-right">
              <span class="realtime-info">{{ currentTime }}</span>
              <div class="header-actions">
                <span class="user-info">{{ userName }} ({{ userRoleName }})</span>
                <button class="btn btn-sm btn-outline-info me-2" @click="goToAccount">
                  <i class="bi bi-person-circle"></i> 账号
                </button>
                <button class="btn btn-sm btn-outline-info" @click="refreshData">
                  <i class="bi bi-arrow-clockwise"></i> 刷新
                </button>
                <button class="btn btn-sm btn-outline-light" @click="goToManagement">
                  管理面板
                </button>
              </div>
            </div>
          </div>
          
          <!-- 第一行：全校就业率统计 + 各学院就业率与进度对比 + 各类型就业占比 -->
          <div class="row g-3 mb-3">
            <!-- 全校就业率统计 -->
            <div class="col-md-3">
              <div class="stat-panel">
                <h5><i class="bi bi-speedometer2"></i> 全校就业率统计</h5>
                <div class="gauge-wrapper">
                  <GaugeChart :value="chartData.overview?.employment_rate || 0" style="height: 220px;" />
                </div>
                <div class="gauge-footer">
                  <span class="highlight-number">{{ chartData.overview?.employment_rate || 0 }}%</span>
                </div>
                <div class="stat-details-horizontal">
                  <div class="stat-item">
                    <span class="label">已就业人数：</span>
                    <span class="value success">{{ chartData.overview?.signed_count || 0 }}</span>
                  </div>
                  <div class="stat-item">
                    <span class="label">总人数：</span>
                    <span class="value primary">{{ chartData.overview?.total_graduates || 0 }}</span>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 各学院就业率与进度对比 -->
            <div class="col-md-6">
              <div class="stat-panel">
                <h5><i class="bi bi-bar-chart-line"></i> 各学院就业率与进度对比</h5>
                <div class="chart-wrapper" style="height: 300px;">
                  <BarChart :data="chartData.college_chart || []" style="height: 100%;" />
                </div>
              </div>
            </div>
            
            <!-- 各类型就业占比 -->
            <div class="col-md-3">
              <div class="stat-panel">
                <h5><i class="bi bi-pie-chart"></i> 各类型就业占比</h5>
                <div class="chart-wrapper" style="height: 220px;">
                  <PieChart :data="chartData.employment_type || []" style="height: 100%;" />
                </div>
                <div class="type-legend">
                  <div v-for="item in chartData.employment_type" :key="item.name" class="legend-item">
                    <span class="legend-dot" :style="{backgroundColor: item.color || '#00bcd4'}"></span>
                    <span class="legend-label">{{ item.name }}</span>
                    <span class="legend-value">{{ ((item.value / (chartData.overview?.signed_count || 1)) * 100).toFixed(2) }}%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 第二行：各学院就业概览 + 学院就业状态占比 + 考公考研比 -->
          <div class="row g-3 mb-3">
            <!-- 各学院就业概览表格 -->
            <div class="col-md-4">
              <div class="stat-panel">
                <h5><i class="bi bi-table"></i> 各学院就业概览</h5>
                <div class="table-responsive" style="max-height: 340px;">
                  <table class="custom-table">
                    <thead>
                      <tr>
                        <th>学院</th>
                        <th>总人数</th>
                        <th>已就业</th>
                        <th>待就业</th>
                        <th>就业率</th>
                        <th>进度条</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="college in chartData.college" :key="college.college">
                        <td>{{ college.college }}</td>
                        <td>{{ college.total }}</td>
                        <td class="text-success">{{ college.employed }}</td>
                        <td class="text-warning">{{ college.unemployed || 0 }}</td>
                        <td :class="getRateClass(college.rate)">{{ college.rate.toFixed(2) }}%</td>
                        <td>
                          <div class="progress-bar-container">
                            <div class="progress-bar-fill" :class="getProgressClass(college.rate)" 
                                 :style="{width: college.rate + '%'}"></div>
                          </div>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
            
            <!-- 学院就业状态占比 -->
            <div class="col-md-4">
              <div class="stat-panel">
                <h5><i class="bi bi-pie-chart"></i> 学院就业状态占比</h5>
                <div class="college-selector">
                  <select v-model="selectedCollege" class="college-select">
                    <option value="">请选择学院</option>
                    <option v-for="college in chartData.college" :key="college.college" :value="college.college">
                      {{ college.college }}
                    </option>
                  </select>
                </div>
                <div class="chart-wrapper" style="height: 240px;">
                  <RingChart :value="selectedCollegeData?.employment_rate || 0" style="height: 100%;" />
                </div>
                <div class="status-legend">
                  <div class="legend-row">
                    <span class="legend-dot success"></span>
                    <span class="legend-text">已就业：{{ selectedCollegeData?.employed || 0 }}人</span>
                  </div>
                  <div class="legend-row">
                    <span class="legend-dot warning"></span>
                    <span class="legend-text">待就业：{{ selectedCollegeData?.unemployed || 0 }}人</span>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 考公考研比 -->
            <div class="col-md-4">
              <div class="stat-panel">
                <h5><i class="bi bi-graph-up"></i> 考公考研比</h5>
                <div class="chart-wrapper" style="height: 240px;">
                  <StackedBarChart :data="chartData.exam_prep || []" style="height: 100%;" />
                </div>
                <div class="exam-legend">
                  <div class="legend-item">
                    <span class="legend-dot" style="background-color: #00bcd4;"></span>
                    <span class="legend-label">考公</span>
                  </div>
                  <div class="legend-item">
                    <span class="legend-dot" style="background-color: #ff9800;"></span>
                    <span class="legend-label">考研</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 第三行：毕业生去向流向图 + 各学院平均薪资 -->
          <div class="row g-3">
            <!-- 毕业生去向流向图 -->
            <div class="col-md-8">
              <div class="stat-panel">
                <h5><i class="bi bi-sankey"></i> 毕业生去向流向图</h5>
                <div class="chart-wrapper" style="height: 300px;">
                  <!-- 待实现桑基图 -->
                  <div class="placeholder-chart">
                    <i class="bi bi-graph-up-arrow"></i>
                    <p>桑基图：展示各学院毕业生去向分布</p>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 各学院平均薪资 -->
            <div class="col-md-4">
              <div class="stat-panel">
                <h5><i class="bi bi-currency-yen"></i> 各学院平均薪资</h5>
                <div class="chart-wrapper" style="height: 260px;">
                  <BarChart :data="chartData.college_salary || []" style="height: 100%;" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 其他角色显示数据大屏 -->
      <template v-else>
      <!-- ===== 左列===== -->
      <div class="dash-col left-col">
        <!-- 中国地图：省份就业分布 -->
        <div class="panel">
          <h6 class="panel-title">毕业生地域分布</h6>
          <ChinaMap :data="chartData.province" style="height: 320px;" />
        </div>
        <!-- 行业分布柱状图 -->
        <div class="panel">
          <h6 class="panel-title"> 行业分布</h6>
          <BarChart :data="chartData.industry" style="height: 220px;" />
        </div>
      </div>

      <!-- ===== 中列 ===== -->
      <div class="dash-col center-col">
        <!-- 就业率仪表盘 -->
        <div class="panel gauge-panel">
          <h6 class="panel-title">当前就业率</h6>
          <GaugeChart :value="chartData.overview.employment_rate" style="height: 300px;" />
        </div>

        <!-- 底部三卡片 -->
        <div class="bottom-cards">
          <!-- 签约情况 -->
          <div class="panel mini-panel">
            <h6 class="panel-title">️ 签约情况</h6>
            <div class="stat-row">
              <span class="stat-label">已签约</span>
              <span class="stat-value text-success">
                {{ chartData.overview.signed_count }}人
              </span>
            </div>
            <div class="stat-row">
              <span class="stat-label">待签约</span>
              <span class="stat-value text-warning">
                {{ chartData.overview.unsigned_count }}人
              </span>
            </div>
          </div>

          <!-- 薪资分布 -->
          <div class="panel mini-panel">
            <h6 class="panel-title"> 薪资分布</h6>
            <PieChart :data="chartData.salary" style="height: 150px;" />
          </div>

          <!-- 就业趋势 -->
          <div class="panel mini-panel">
            <h6 class="panel-title"> 就业趋势</h6>
            <LineChart :data="chartData.trend" style="height: 150px;" />
          </div>
        </div>
      </div>

      <!-- ===== 右列 ===== -->
      <div class="dash-col right-col">
        <!-- AI 分析卡片 -->
        <div class="panel ai-panel">
          <h6 class="panel-title"> AI 助手分析</h6>
          <AICard :report="aiReport" :loading="aiLoading"
                  @refresh="loadAIReport" />
        </div>
        <!-- 平均待遇卡片 -->
        <div class="panel">
          <h6 class="panel-title"> 平均待遇</h6>
          <div class="big-number">
            <span class="number">{{ avgSalary }}</span>
            <span class="unit">元/月</span>
          </div>
        </div>
        <!-- 专业匹配度 -->
        <div class="panel">
          <h6 class="panel-title"> 专业匹配度</h6>
          <RingChart :value="chartData.match_rate.match_rate"
                     style="height: 150px;" />
        </div>
      </div>
      </template>
    </div>

    <!-- 加载状态 - 艺术化动画 -->
    <div v-else class="loading-state">
      <div class="artistic-loader">
        <div class="loader-circle"></div>
        <div class="loader-circle"></div>
        <div class="loader-circle"></div>
        <p class="loading-text">数据加载中...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getAllCharts } from '@/api/chart'
import { generateReport } from '@/api/ai'

const router = useRouter()

// 导入所有图表组件
import ChinaMap from '@/components/charts/ChinaMap.vue'
import BarChart from '@/components/charts/BarChart.vue'
import PieChart from '@/components/charts/PieChart.vue'
import LineChart from '@/components/charts/LineChart.vue'
import GaugeChart from '@/components/charts/GaugeChart.vue'
import RingChart from '@/components/charts/RingChart.vue'
import StackedBarChart from '@/components/charts/StackedBarChart.vue'
import AICard from '@/components/AICard.vue'

const userStore = useUserStore()
const userName = computed(() => userStore.userName)
const userRole = computed(() => userStore.userRole)
const userRoleName = computed(() => {
  const roleMap = {
    'student': '学生',
    'counselor': '辅导员',
    'teacher': '教师（就业办）',
    'department': '院系管理员',
    'admin': '系统管理员'
  }
  return roleMap[userStore.userRole] || userStore.userRole
})

const loaded = ref(false)
const chartData = ref({})
const aiReport = ref('')
const aiLoading = ref(false)
const currentTime = ref('')
const selectedCollege = ref('')

// 更新时间
function updateTime() {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}

// 获取选中学院的数据
const selectedCollegeData = computed(() => {
  if (!selectedCollege.value) return null
  const college = chartData.value.college?.find(c => c.college === selectedCollege.value)
  if (!college) return null
  return {
    employed: college.employed,
    unemployed: college.unemployed || 0,
    total: college.total,
    employment_rate: college.rate
  }
})

// 计算平均薪资（基于薪资分布估算）
const avgSalary = computed(() => {
  const salary = chartData.value?.salary || []
  const midPoints = { '4K 以下': 3000, '4K-6K': 5000, '6K-10K': 8000, '10K 以上': 12000 }
  let total = 0, count = 0
  salary.forEach(item => {
    const mid = midPoints[item.name] || 5000
    total += mid * item.value
    count += item.value
  })
  return count > 0 ? Math.round(total / count) : 0
})

// 加载所有图表数据
async function refreshData() {
  loaded.value = false
  try {
    const res = await getAllCharts()
    if (res.success) {
      chartData.value = res.data
      // 模拟短暂的加载延迟，让动画更流畅
      await new Promise(resolve => setTimeout(resolve, 300))
      loaded.value = true
    }
  } catch (e) {
    console.error('数据加载失败', e)
    alert('数据加载失败，请刷新重试')
  }
}

// 跳转到账号管理
function goToAccount() {
  router.push('/account')
}

// 跳转到管理面板（根据角色不同）
function goToManagement() {
  const role = userStore.userRole
  const roleRoutes = {
    'student': '/student/info',
    'counselor': '/counselor/review',
    'department': '/department/review',
    'admin': '/admin/users'
  }
  const route = roleRoutes[role] || '/dashboard'
  router.push(route)
}

// 加载 AI 分析报告
async function loadAIReport() {
  aiLoading.value = true
  try {
    const res = await generateReport()
    if (res.success) {
      aiReport.value = res.data.ai_report
    }
  } catch (e) {
    aiReport.value = 'AI 分析暂时不可用'
  } finally {
    aiLoading.value = false
  }
}

// 初始化时间更新
onMounted(() => {
  updateTime()
  setInterval(updateTime, 1000)
})

// 获取就业率样式类
function getRateClass(rate) {
  if (rate >= 90) return 'text-success fw-bold'
  if (rate >= 70) return 'text-primary'
  if (rate >= 60) return 'text-warning'
  return 'text-danger fw-bold'
}

// 获取进度条样式类
function getProgressClass(rate) {
  if (rate >= 90) return 'bg-success'
  if (rate >= 70) return 'bg-primary'
  if (rate >= 60) return 'bg-warning'
  return 'bg-danger'
}

onMounted(() => {
  refreshData()
  loadAIReport()
})
</script>

<style scoped>
/*===== 大屏深色科技风格 ===== */
.dashboard {
  min-height: 100vh;
  background: radial-gradient(ellipse at 50% 0%, #0a2540 0%, #001020 100%);
  color: #e0e6ed;
  padding: 1rem;
}

/* 管理员视图样式 */
.admin-view {
  width: 100%;
  padding: 2rem;
}

.admin-dashboard h3 {
  font-size: 2rem;
  color: #00bcd4;
  margin-bottom: 2rem;
  text-align: center;
}

.admin-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.admin-card {
  background: rgba(10, 37, 64, 0.8);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 15px;
  padding: 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
}

.admin-card:hover {
  transform: translateY(-5px);
  border-color: rgba(0, 188, 212, 0.6);
  box-shadow: 0 10px 40px rgba(0, 188, 212, 0.3);
}

.admin-card i {
  font-size: 3rem;
  color: #00bcd4;
  margin-bottom: 1rem;
  display: block;
}

.admin-card h5 {
  font-size: 1.3rem;
  color: #4fc3f7;
  margin-bottom: 0.5rem;
}

.admin-card p {
  color: #90caf9;
  font-size: 0.9rem;
  margin: 0;
}

/* 教师视图样式 - 深蓝色科技风格 */
.teacher-view {
  width: 100%;
  min-height: 100vh;
  padding-top: 0; /* 移除顶部间距，让导航栏完全覆盖 */
  background: radial-gradient(ellipse at 50% 0%, #0a2540 0%, #001020 100%);
  overflow-x: hidden; /* 防止横向滚动 */
}

.teacher-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  text-align: center;
  padding: 1rem 1.5rem;
  background: linear-gradient(135deg, rgba(10, 37, 64, 0.95) 0%, rgba(0, 16, 32, 0.98) 100%);
  border-bottom: 2px solid rgba(0, 188, 212, 0.3);
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 20px rgba(0, 188, 212, 0.15);
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 80px; /* 增加导航栏高度 */
}

.header-left {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.user-info {
  color: #4fc3f7;
  font-size: 0.85rem; /* 减小用户信息字体 */
  white-space: nowrap;
  margin-right: 0.5rem;
}

.teacher-header h3 {
  font-size: 1.5rem; /* 调整标题字体 */
  background: linear-gradient(90deg, #00bcd4, #4fc3f7, #00bcd4);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: bold;
  letter-spacing: 2px;
  margin: 0;
  animation: gradientShine 3s ease-in-out infinite;
  white-space: nowrap;
}

@keyframes gradientShine {
  0%, 100% { background-position: 0% center; }
  50% { background-position: 100% center; }
}

.realtime-info {
  color: #4fc3f7;
  font-size: 0.8rem; /* 减小时间字体 */
  letter-spacing: 1px;
  margin: 0;
  white-space: nowrap;
}

.teacher-dashboard {
  animation: fadeIn 0.5s ease-in;
  padding: 1rem 1rem 1rem 1rem; /* 添加顶部内边距 */
  max-width: 1920px;
  margin: 0 auto;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.stat-panel {
  background: linear-gradient(135deg, rgba(10, 37, 64, 0.8) 0%, rgba(0, 16, 32, 0.9) 100%);
  border: 1px solid rgba(0, 188, 212, 0.25);
  border-radius: 12px;
  padding: 1rem; /* 减小内边距 */
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 20px rgba(0, 188, 212, 0.1);
  transition: all 0.3s ease;
  height: 100%;
  overflow: hidden;
}

.stat-panel:hover {
  border-color: rgba(0, 188, 212, 0.5);
  box-shadow: 0 12px 48px rgba(0, 188, 212, 0.25);
  transform: translateY(-2px);
}

.stat-panel h5 {
  font-size: 0.95rem; /* 减小面板标题字体 */
  color: #4fc3f7;
  margin-bottom: 0.8rem; /* 减小间距 */
  font-weight: 600;
  letter-spacing: 0.5px;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.stat-panel h5 i {
  font-size: 1.2rem; /* 减小图标大小 */
}

.gauge-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 1rem;
}

.gauge-footer {
  text-align: center;
  margin-top: 1rem;
}

.highlight-number {
  font-size: 1.8rem; /* 减小高亮数字大小 */
  font-weight: 700;
  background: linear-gradient(135deg, #00bcd4, #4fc3f7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 20px rgba(0, 188, 212, 0.5);
}

.stat-details-horizontal {
  display: flex;
  justify-content: space-around;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(79, 195, 247, 0.2);
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.3rem;
}

.stat-item .label {
  color: #90caf9;
  font-size: 0.85rem;
}

.stat-item .value {
  font-size: 1.2rem; /* 减小统计数值字体 */
  font-weight: 700;
}

.stat-item .value.success {
  color: #00e676;
}

.stat-item .value.primary {
  color: #00bcd4;
}

.chart-wrapper {
  width: 100%;
  height: 100%;
  min-height: 160px; /* 减小图表最小高度 */
}

.type-legend {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(79, 195, 247, 0.2);
}

.legend-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.4rem 0;
  font-size: 0.85rem;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  display: inline-block;
  margin-right: 0.5rem;
  box-shadow: 0 0 8px currentColor;
}

.legend-label {
  flex: 1;
  color: #90caf9;
}

.legend-value {
  color: #4fc3f7;
  font-weight: 600;
}

/* 表格样式 */
.table-responsive {
  max-height: 300px; /* 减小表格最大高度 */
  overflow-y: auto;
}

.custom-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 0.8rem; /* 减小表格字体 */
}

.custom-table thead th {
  background: rgba(0, 188, 212, 0.15);
  color: #4fc3f7;
  font-weight: 600;
  padding: 0.5rem 0.3rem; /* 减小表头内边距 */
  text-align: center;
  border-bottom: 2px solid rgba(0, 188, 212, 0.3);
  position: sticky;
  top: 0;
  backdrop-filter: blur(5px);
  z-index: 10;
  font-size: 0.75rem; /* 减小表头字体 */
}

.custom-table tbody td {
  padding: 0.4rem 0.3rem; /* 减小单元格内边距 */
  text-align: center;
  border-bottom: 1px solid rgba(79, 195, 247, 0.1);
  color: #e0e6ed;
  font-size: 0.75rem; /* 减小单元格字体 */
}

.custom-table tbody tr {
  transition: all 0.2s ease;
}

.custom-table tbody tr:hover {
  background: rgba(0, 188, 212, 0.1);
}

.progress-bar-container {
  width: 100%;
  height: 14px;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 8px;
  overflow: hidden;
  display: inline-block;
}

.progress-bar-fill {
  height: 100%;
  border-radius: 10px;
  transition: width 0.5s ease;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 5px;
  font-size: 0.7rem;
  font-weight: 600;
  color: #fff;
}

/* 学院选择器 */
.college-selector {
  margin-bottom: 1rem;
}

.college-select {
  width: 100%;
  padding: 0.6rem 1rem;
  background: rgba(0, 16, 32, 0.8);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 8px;
  color: #4fc3f7;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.college-select:hover {
  border-color: rgba(0, 188, 212, 0.5);
}

.college-select:focus {
  outline: none;
  border-color: #00bcd4;
  box-shadow: 0 0 15px rgba(0, 188, 212, 0.3);
}

.status-legend {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(79, 195, 247, 0.2);
}

.legend-row {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0.4rem 0;
  font-size: 0.9rem;
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-dot.success {
  background-color: #00e676 !important;
  box-shadow: 0 0 8px #00e676;
}

.legend-dot.warning {
  background-color: #ff9800 !important;
  box-shadow: 0 0 8px #ff9800;
}

.legend-text {
  color: #90caf9;
}

.exam-legend {
  display: flex;
  justify-content: space-around;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(79, 195, 247, 0.2);
}

.exam-legend .legend-item {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.exam-legend .legend-dot {
  width: 10px;
  height: 10px;
}

.exam-legend .legend-label {
  color: #90caf9;
  font-size: 0.85rem;
}

/* 占位图表 */
.placeholder-chart {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 16, 32, 0.5);
  border-radius: 10px;
  border: 2px dashed rgba(0, 188, 212, 0.3);
  color: #4fc3f7;
  gap: 1rem;
}

.placeholder-chart i {
  font-size: 3rem;
  opacity: 0.5;
}

.placeholder-chart p {
  margin: 0;
  font-size: 0.9rem;
  opacity: 0.7;
}

/* 响应式调整 */
@media (max-width: 1400px) {
  .teacher-header h3 {
    font-size: 1.2rem;
  }
  
  .realtime-info {
    font-size: 0.75rem;
  }
  
  .highlight-number {
    font-size: 1.6rem;
  }
  
  .stat-panel {
    padding: 1rem;
  }
  
  .custom-table {
    font-size: 0.75rem;
  }
  
  .user-info {
    font-size: 0.8rem;
  }
}

@media (max-width: 1200px) {
  .teacher-view {
    padding-top: 70px;
  }
  
  .teacher-header {
    height: 60px;
    padding: 0.6rem 1rem;
  }
  
  .teacher-header h3 {
    font-size: 1rem;
  }
  
  .header-right {
    gap: 0.8rem;
  }
  
  .user-info {
    display: none;
  }
  
  .header-actions .btn {
    padding: 0.2rem 0.5rem;
    font-size: 0.75rem;
  }
}

@media (max-width: 992px) {
  .teacher-header h3 {
    font-size: 0.9rem;
  }
  
  .header-actions .btn {
    padding: 0.2rem 0.3rem;
    font-size: 0.7rem;
  }
}

/* 滚动条美化 */
.table-responsive::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.table-responsive::-webkit-scrollbar-track {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 3px;
}

.table-responsive::-webkit-scrollbar-thumb {
  background: rgba(0, 188, 212, 0.3);
  border-radius: 3px;
}

.table-responsive::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 188, 212, 0.5);
}

.dash-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.5rem;
  border-bottom: 2px solid rgba(0, 188, 212, 0.3);
  margin-bottom: 1.5rem;
}
.dash-header h2 {
  font-size: 2rem;
  background: linear-gradient(90deg, #00bcd4, #4fc3f7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  font-weight: bold;
  letter-spacing: 2px;
}

.dash-body {
  display: flex;
  gap: 1.5rem;
  height: calc(100vh - 120px);
}
.dash-col { display: flex; flex-direction: column; gap: 1.5rem; }
.left-col { flex: 3; min-width: 350px; }
.center-col { flex: 4; min-width: 400px; }
.right-col { flex: 2.8; min-width: 320px; }

/*面板卡片样式 */
.panel {
  background: rgba(10, 37, 64, 0.8);
  border: 2px solid rgba(0, 188, 212, 0.2);
  border-radius: 15px;
  padding: 1.5rem;
  flex: 1;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 32px rgba(0, 188, 212, 0.1);
}
.panel-title {
  font-size: 1.2rem;
  color: #4fc3f7;
  margin-bottom: 1rem;
  border-bottom: 2px solid rgba(79, 195, 247, 0.2);
  padding-bottom: 0.5rem;
  font-weight: bold;
}

.bottom-cards { display: flex; gap: 1rem; flex: 1; }
.mini-panel { flex: 1; }

/* 统计数字*/
.big-number { text-align: center; padding: 2rem; }
.big-number .number {
  font-size: 3.5rem;
  font-weight: 700;
  color: #00bcd4;
  text-shadow: 0 0 20px rgba(0, 188, 212, 0.5);
}
.big-number .unit {
  font-size: 1.3rem;
  color: #90caf9;
  margin-left: 0.5rem;
}
.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 0.8rem 0;
  font-size: 1.1rem;
}
.stat-value { font-weight: 700; font-size: 1.4rem; }
.stat-label { font-size: 1.1rem; color: #90caf9; }

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 80vh;
}

/* 艺术化加载动画 */
.artistic-loader {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30px;
}

.loader-circle {
  position: absolute;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 3px solid transparent;
  border-top-color: #667eea;
  border-right-color: #764ba2;
  animation: rotate 2s cubic-bezier(0.68, -0.55, 0.265, 1.55) infinite;
}

.loader-circle:nth-child(2) {
  width: 60px;
  height: 60px;
  border-top-color: #f093fb;
  border-right-color: #f5576c;
  animation-delay: 0.2s;
}

.loader-circle:nth-child(3) {
  width: 40px;
  height: 40px;
  border-top-color: #4facfe;
  border-right-color: #00f2fe;
  animation-delay: 0.4s;
}

@keyframes rotate {
  0% {
    transform: rotate(0deg) scale(1);
    opacity: 1;
  }
  50% {
    transform: rotate(180deg) scale(1.1);
    opacity: 0.8;
  }
  100% {
    transform: rotate(360deg) scale(1);
    opacity: 1;
  }
}

.loading-text {
  margin-top: 60px;
  font-family: var(--font-heading);
  font-size: 1.5rem;
  background: linear-gradient(45deg, #667eea, #764ba2, #f093fb, #f5576c);
  background-size: 300% 300%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradientShift 3s ease infinite, pulse 1.5s ease-in-out infinite;
  letter-spacing: 2px;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.7; transform: scale(1.05); }
}

/* 优化加载提示 */
.loading-text::after {
  content: '...';
  animation: ellipsis 1.5s infinite;
}

@keyframes ellipsis {
  0% { content: ''; }
  33% { content: '.'; }
  66% { content: '..'; }
  100% { content: '...'; }
}
</style>
