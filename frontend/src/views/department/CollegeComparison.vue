<template>
  <div class="college-stats">
    <h4><i class="bi bi-bar-chart-line"></i> 各学院就业率对比</h4>
    
    <div class="stats-cards" v-if="collegeData && collegeData.length > 0">
      <div class="stat-card">
        <div class="stat-label">学院总数</div>
        <div class="stat-value">{{ collegeData.length }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">平均就业率</div>
        <div class="stat-value text-success">{{ averageRate }}%</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">最高就业率</div>
        <div class="stat-value text-primary">{{ maxRate }}%</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">最低就业率</div>
        <div class="stat-value text-warning">{{ minRate }}%</div>
      </div>
    </div>

    <div class="chart-container mt-4">
      <h6>各学院就业率对比</h6>
      <BarChart :data="barChartData" style="height: 400px;" />
    </div>

    <div class="table-container mt-4">
      <h6>各学院详细数据</h6>
      <table class="table table-striped">
        <thead>
          <tr>
            <th>学院</th>
            <th>总人数</th>
            <th>已就业</th>
            <th>待就业</th>
            <th>就业率</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="college in paginatedCollegeData" :key="college.name">
            <td>{{ college.name }}</td>
            <td>{{ college.total }}</td>
            <td class="text-success">{{ college.employed }}</td>
            <td class="text-warning">{{ college.pending }}</td>
            <td>
              <span :class="getRateClass(college.rate)">
                {{ college.rate }}%
              </span>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- 分页 -->
      <Pagination
        v-model:currentPage="pagination.page"
        v-model:pageSize="pagination.size"
        :total="collegeData.length"
        @change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import BarChart from '@/components/charts/BarChart.vue'
import Pagination from '@/components/Pagination.vue'
import axios from 'axios'

const collegeData = ref([])
const loading = ref(false)

const pagination = ref({
  page: 1,
  size: 20
})

const paginatedCollegeData = computed(() => {
  const start = (pagination.value.page - 1) * pagination.value.size
  const end = start + pagination.value.size
  return collegeData.value.slice(start, end)
})

function handlePageChange() {
  // 分页变化时自动重新计算 paginatedCollegeData
}

const averageRate = computed(() => {
  if (!collegeData.value || collegeData.value.length === 0) return 0
  const total = collegeData.value.reduce((sum, c) => sum + c.rate, 0)
  return Math.round(total / collegeData.value.length)
})

const maxRate = computed(() => {
  if (!collegeData.value || collegeData.value.length === 0) return 0
  return Math.max(...collegeData.value.map(c => c.rate))
})

const minRate = computed(() => {
  if (!collegeData.value || collegeData.value.length === 0) return 0
  return Math.min(...collegeData.value.map(c => c.rate))
})

const barChartData = computed(() => {
  if (!collegeData.value) return []
  return collegeData.value.map(c => ({
    name: c.name,
    value: c.rate
  }))
})

function getRateClass(rate) {
  if (rate >= 90) return 'text-success'
  if (rate >= 70) return 'text-warning'
  return 'text-danger'
}

async function loadData() {
  loading.value = true
  try {
    const token = localStorage.getItem('token')
    const res = await axios.get('http://127.0.0.1:5000/api/chart/all', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (res.data.code === 200 && res.data.data.college) {
      collegeData.value = res.data.data.college.map(item => ({
        name: item.name,
        total: item.total,
        employed: item.employed,
        pending: item.total - item.employed,
        rate: item.rate
      }))
    }
  } catch (error) {
    console.error('加载失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.college-stats {
  width: 100%;
  padding: 2rem;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: rgba(10, 37, 64, 0.8);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
  border-color: rgba(0, 188, 212, 0.6);
  box-shadow: 0 5px 20px rgba(0, 188, 212, 0.3);
}

.stat-label {
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.7);
  margin-bottom: 0.5rem;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #00bcd4;
}

.chart-container, .table-container {
  background: rgba(10, 37, 64, 0.6);
  border: 2px solid rgba(0, 188, 212, 0.3);
  border-radius: 12px;
  padding: 1.5rem;
}

.chart-container h6, .table-container h6 {
  color: #fff;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.table-container {
  max-height: 400px;
  overflow-y: auto;
}

.table-container table {
  margin-bottom: 0;
}

.table-container th {
  color: #00bcd4;
  font-weight: 600;
  white-space: nowrap;
}

.table-container td {
  color: rgba(255, 255, 255, 0.9);
  vertical-align: middle;
}
</style>
