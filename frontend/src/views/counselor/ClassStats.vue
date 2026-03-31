<template>
  <div class="class-stats">
    <h4><i class="bi bi-bar-chart-line"></i> 班级就业率统计</h4>
    
    <div class="stats-cards" v-if="statsData">
      <div class="stat-card">
        <div class="stat-label">总人数</div>
        <div class="stat-value">{{ statsData.total }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">已就业</div>
        <div class="stat-value text-success">{{ statsData.employed }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">待就业</div>
        <div class="stat-value text-warning">{{ statsData.pending }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">就业率</div>
        <div class="stat-value" :class="rateClass">{{ statsData.rate }}%</div>
      </div>
    </div>

    <div class="chart-container mt-4">
      <h6>班级就业情况</h6>
      <BarChart :data="barChartData" style="height: 300px;" />
    </div>

    <div class="student-list mt-4">
      <h6>学生就业明细</h6>
      <table class="table table-striped">
        <thead>
          <tr>
            <th>学号</th>
            <th>姓名</th>
            <th>就业状态</th>
            <th>单位</th>
            <th>薪资</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in paginatedStudents" :key="student.id">
            <td>{{ student.student_id }}</td>
            <td>{{ student.name }}</td>
            <td>
              <span :class="statusClass(student.employ_status)">
                {{ student.employ_status }}
              </span>
            </td>
            <td>{{ student.company_name || '-' }}</td>
            <td>{{ student.salary_range || '-' }}</td>
          </tr>
        </tbody>
      </table>

      <!-- 分页 -->
      <Pagination
        :current-page="pagination.page"
        :page-size="pagination.size"
        :total="students.length"
        @update:current-page="(val) => pagination.page = val"
        @update:page-size="(val) => { pagination.size = val; pagination.page = 1 }"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useUserStore } from '@/stores/user'
import BarChart from '@/components/charts/BarChart.vue'
import Pagination from '@/components/Pagination.vue'
import { getStudentList } from '@/api/counselor'

const userStore = useUserStore()
const statsData = ref(null)
const students = ref([])

const pagination = reactive({
  page: 1,
  size: 20
})

const paginatedStudents = computed(() => {
  const start = (pagination.page - 1) * pagination.size
  const end = start + pagination.size
  return students.value.slice(start, end)
})

const rateClass = computed(() => {
  if (!statsData.value) return ''
  const rate = statsData.value.rate
  if (rate >= 90) return 'text-success'
  if (rate >= 70) return 'text-warning'
  return 'text-danger'
})

const barChartData = computed(() => {
  if (!statsData.value) return []
  return [
    { name: '已就业', value: statsData.value.employed },
    { name: '待就业', value: statsData.value.pending }
  ]
})

function statusClass(status) {
  const map = {
    '已就业': 'badge bg-success',
    '待就业': 'badge bg-warning',
    '升学': 'badge bg-info'
  }
  return map[status] || 'badge bg-secondary'
}

async function loadData() {
  try {
    const res = await getStudentList()
    if (res.success) {
      students.value = res.data.items || []
      pagination.page = 1
      calculateStats()
    }
  } catch (e) {
    console.error('加载失败', e)
  }
}

function calculateStats() {
  const total = students.value.length
  const employed = students.value.filter(s => s.employ_status === '已就业').length
  const pending = total - employed
  
  statsData.value = {
    total,
    employed,
    pending,
    rate: total > 0 ? Math.round(employed / total * 100) : 0
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.class-stats {
  padding: 2rem;
}
.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.5rem;
}
.stat-card {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 10px;
  text-align: center;
}
.stat-label {
  font-size: 0.9rem;
  color: #6c757d;
  margin-bottom: 0.5rem;
}
.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #0d6efd;
}
</style>
