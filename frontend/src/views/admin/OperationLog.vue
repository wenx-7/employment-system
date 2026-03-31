<!--
===================================================
系统操作日志页面
---------------------------------------------------
作用：查看全系统的操作日志记录
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4"> 操作日志</h4>

      <!-- 筛选栏 -->
      <div class="card mb-4">
        <div class="card-body">
          <div class="row g-3">
            <div class="col-md-12">
              <p class="text-muted mb-0">
                <i class="bi bi-info-circle"></i> 本页面显示审核操作日志，记录所有学生的就业信息提交、审核通过、驳回等操作
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- 数据表格 -->
      <div class="card">
        <div class="card-header">
          <strong>操作日志列表</strong>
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
                <th>ID</th>
                <th>审核人</th>
                <th>操作类型</th>
                <th>原状态</th>
                <th>新状态</th>
                <th>审核意见</th>
                <th>操作时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td>{{ item.id }}</td>
                <td>{{ item.operator_name || '-' }}</td>
                <td>
                  <span :class="getActionClass(item.action)">
                    {{ getActionText(item.action) }}
                  </span>
                </td>
                <td>{{ item.from_status || '-' }}</td>
                <td>{{ item.to_status || '-' }}</td>
                <td>{{ item.comment || '-' }}</td>
                <td>{{ formatDate(item.created_at) }}</td>
              </tr>
            </tbody>
          </table>

          <!-- 分页 -->
          <Pagination
            v-model:currentPage="pagination.page"
            v-model:pageSize="pagination.size"
            :total="pagination.total"
            @change="({ page, size }) => { 
              if (page) pagination.page = page
              if (size) { pagination.size = size; pagination.page = 1 }
              loadData()
            }"
          />
        </div>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { getOperationLogs } from '@/api/admin'
import Pagination from '@/components/Pagination.vue'

const loading = ref(false)
const list = ref([])

const filters = reactive({})

const pagination = reactive({
  page: 1,
  size: 20,
  total: 0,
  pages: 0
})

async function loadData() {
  loading.value = true
  try {
    const res = await getOperationLogs({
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

function changePage(page) {
  if (page < 1 || page > pagination.pages) return
  pagination.page = page
  loadData()
}

function getActionText(action) {
  const map = {
    submit: '提交',
    approve: '通过',
    reject: '驳回'
  }
  return map[action] || action
}

function getActionClass(action) {
  const map = {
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
    minute: '2-digit'
  })
}

onMounted(loadData)
</script>
