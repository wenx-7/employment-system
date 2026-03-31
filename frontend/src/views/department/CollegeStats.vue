<!--
===================================================
院系统计页面
---------------------------------------------------
作用：展示本院系各专业的就业数据统计
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4"> 院系统计分析</h4>

      <!-- 筛选栏 -->
      <div class="card mb-4">
        <div class="card-body">
          <div class="row g-3">
            <div class="col-md-6">
              <input v-model="filters.major" class="form-control" placeholder="专业名称" />
            </div>
            <div class="col-md-6">
              <button @click="loadData" class="btn btn-primary w-100">
                <i class="bi bi-search"></i> 查询
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 统计卡片 -->
      <div class="row g-4 mb-4">
        <div class="col-md-3">
          <div class="card bg-primary text-white h-100">
            <div class="card-body text-center">
              <h6 class="card-title">总人数</h6>
              <h2 class="display-4">{{ stats.total || 0 }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-success text-white h-100">
            <div class="card-body text-center">
              <h6 class="card-title">已就业</h6>
              <h2 class="display-4">{{ stats.employed || 0 }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-info text-white h-100">
            <div class="card-body text-center">
              <h6 class="card-title">就业率</h6>
              <h2 class="display-4">{{ stats.rate || 0 }}%</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card bg-warning text-dark h-100">
            <div class="card-body text-center">
              <h6 class="card-title">待就业</h6>
              <h2 class="display-4">{{ stats.unemployed || 0 }}</h2>
            </div>
          </div>
        </div>
      </div>

      <!-- 各专业统计表 -->
      <div class="card">
        <div class="card-header">
          <strong>各专业就业统计</strong>
        </div>
        <div class="card-body">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary"></div>
          </div>

          <div v-else-if="majors.length === 0" class="text-center py-5 text-muted">
            暂无数据
          </div>

          <table v-else class="table table-hover">
            <thead>
              <tr>
                <th>专业</th>
                <th>总人数</th>
                <th>已就业</th>
                <th>待就业</th>
                <th>升学</th>
                <th>自主创业</th>
                <th>参军入伍</th>
                <th>就业率</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in paginatedMajors" :key="item.major">
                <td>{{ item.major }}</td>
                <td>{{ item.total }}</td>
                <td>{{ item.employed }}</td>
                <td>{{ item.unemployed }}</td>
                <td>{{ item.further_edu }}</td>
                <td>{{ item.entrepreneurship }}</td>
                <td>{{ item.military }}</td>
                <td>
                  <span :class="getRateClass(item.rate)">
                    {{ item.rate }}%
                  </span>
                </td>
              </tr>
            </tbody>
          </table>

          <!-- 分页 -->
          <Pagination
            v-model:currentPage="pagination.page"
            v-model:pageSize="pagination.size"
            :total="majors.length"
            @change="handlePageChange"
          />
        </div>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import Pagination from '@/components/Pagination.vue'
import { getCollegeStats } from '@/api/department'

const loading = ref(false)
const stats = ref({})
const majors = ref([])

const pagination = ref({
  page: 1,
  size: 20
})

const paginatedMajors = computed(() => {
  const start = (pagination.value.page - 1) * pagination.value.size
  const end = start + pagination.value.size
  return majors.value.slice(start, end)
})

const filters = reactive({
  major: ''
})

async function loadData() {
  loading.value = true
  try {
    const res = await getCollegeStats(filters)
    if (res.success) {
      stats.value = res.data.overview || {}
      majors.value = res.data.majors || []
    }
  } catch (e) {
    console.error('加载失败', e)
  } finally {
    loading.value = false
  }
}

function getRateClass(rate) {
  if (rate >= 90) return 'badge bg-success'
  if (rate >= 70) return 'badge bg-info'
  if (rate >= 50) return 'badge bg-warning'
  return 'badge bg-danger'
}

function handlePageChange() {
  // 分页变化时自动重新计算 paginatedMajors
}

onMounted(loadData)
</script>
