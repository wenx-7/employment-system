<!--
===================================================
院系管理员终审列表页面
---------------------------------------------------
作用：展示待终审的学生就业信息，支持审核操作
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4"> 就业信息终审管理</h4>

      <!-- 筛选栏 -->
      <div class="card mb-4">
        <div class="card-body">
          <div class="row g-3">
            <div class="col-md-3">
              <input v-model="filters.student_id" class="form-control" placeholder="学号" />
            </div>
            <div class="col-md-3">
              <input v-model="filters.name" class="form-control" placeholder="姓名" />
            </div>
            <div class="col-md-3">
              <select v-model="filters.status" class="form-select">
                <option value="">全部状态</option>
                <option value="counselor_approved">待终审</option>
                <option value="approved">已通过</option>
                <option value="dept_rejected">已退回</option>
              </select>
            </div>
            <div class="col-md-3">
              <button @click="loadData" class="btn btn-primary w-100">
                <i class="bi bi-search"></i> 查询
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 数据表格 -->
      <div class="card">
        <div class="card-header">
          <strong>终审列表</strong>
        </div>
        <div class="card-body">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary"></div>
          </div>

          <div v-else-if="list.length === 0" class="text-center py-5 text-muted">
            暂无数据
          </div>

          <table v-else class="table table-hover">
            <thead>
              <tr>
                <th>学号</th>
                <th>姓名</th>
                <th>学院</th>
                <th>专业</th>
                <th>就业状态</th>
                <th>就业单位</th>
                <th>辅导员意见</th>
                <th>当前状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td>{{ item.student_id }}</td>
                <td>{{ item.name }}</td>
                <td>{{ item.college }}</td>
                <td>{{ item.major }}</td>
                <td>
                  <span :class="getStatusClass(item.employ_status)">
                    {{ item.employ_status }}
                  </span>
                </td>
                <td>{{ item.company_name || '-' }}</td>
                <td>
                  <small v-if="item.counselor_comment">{{ item.counselor_comment }}</small>
                  <span v-else class="text-muted">-</span>
                </td>
                <td>
                  <span :class="getAuditStatusClass(item.audit_status)">
                    {{ getAuditStatusText(item.audit_status) }}
                  </span>
                </td>
                <td>
                  <button 
                    v-if="item.audit_status === 'counselor_approved'"
                    @click="showDetail(item)" 
                    class="btn btn-sm btn-primary me-2">
                    审核
                  </button>
                  <button 
                    v-else
                    @click="showDetail(item)" 
                    class="btn btn-sm btn-outline-secondary">
                    查看
                  </button>
                </td>
              </tr>
            </tbody>
          </table>

          <!-- 分页 -->
          <Pagination
            v-model:currentPage="pagination.page"
            v-model:pageSize="pagination.size"
            :total="pagination.total"
            @change="handlePageChange"
          />
        </div>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { getDeptReviewList } from '@/api/department'
import Pagination from '@/components/Pagination.vue'

const router = useRouter()
const loading = ref(false)
const list = ref([])

const filters = reactive({
  student_id: '',
  name: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  size: 20,
  total: 0,
  pages: 0
})

async function loadData() {
  loading.value = true
  try {
    const res = await getDeptReviewList({
      ...filters,
      page: pagination.page,
      size: pagination.size
    })
    if (res.success) {
      list.value = res.data.items || []
      pagination.total = res.data.total || 0
      pagination.pages = Math.ceil(pagination.total / pagination.size) || 0
    }
  } catch (e) {
    console.error('加载失败', e)
  } finally {
    loading.value = false
  }
}

function showDetail(item) {
  // 跳转到终审详情页面
  router.push(`/department/review/${item.id}`)
}

function changePage(page) {
  if (page < 1 || page > pagination.pages) return
  pagination.page = page
  loadData()
}

function handlePageChange({ page, size }) {
  if (page) {
    pagination.page = page
  }
  if (size) {
    pagination.size = size
    pagination.page = 1 // 改变每页数量时重置到第一页
  }
  loadData()
}

function getStatusClass(status) {
  const map = {
    '已就业': 'badge bg-success',
    '待就业': 'badge bg-warning',
    '升学': 'badge bg-info',
    '自主创业': 'badge bg-primary',
    '参军入伍': 'badge bg-danger'
  }
  return map[status] || 'badge bg-secondary'
}

function getAuditStatusText(status) {
  const map = {
    counselor_approved: '待终审',
    approved: '已通过',
    dept_rejected: '已退回'
  }
  return map[status] || status
}

function getAuditStatusClass(status) {
  const map = {
    counselor_approved: 'badge bg-warning',
    approved: 'badge bg-success',
    dept_rejected: 'badge bg-danger'
  }
  return map[status] || 'badge bg-secondary'
}

onMounted(loadData)
</script>
