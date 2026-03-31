<!--
===================================================
辅导员审核详情页面
---------------------------------------------------
作用：查看学生就业信息详情，进行初审操作
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container" style="max-width: 900px;">
      <h4 class="mb-4"> 就业信息审核详情</h4>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else-if="info" class="card mb-4">
        <div class="card-header bg-light d-flex justify-content-between align-items-center">
          <strong>基本信息</strong>
          <span :class="getAuditStatusClass(info.audit_status)">
            {{ getAuditStatusText(info.audit_status) }}
          </span>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="text-muted small">学号</label>
              <div>{{ info.student_id }}</div>
            </div>
            <div class="col-md-4 mb-3">
              <label class="text-muted small">姓名</label>
              <div>{{ info.name }}</div>
            </div>
            <div class="col-md-4 mb-3">
              <label class="text-muted small">性别</label>
              <div>{{ info.gender }}</div>
            </div>
            <div class="col-md-4 mb-3">
              <label class="text-muted small">学院</label>
              <div>{{ info.college }}</div>
            </div>
            <div class="col-md-4 mb-3">
              <label class="text-muted small">专业</label>
              <div>{{ info.major }}</div>
            </div>
            <div class="col-md-4 mb-3">
              <label class="text-muted small">班级</label>
              <div>{{ info.class_name }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 就业信息 -->
      <div v-if="info" class="card mb-4">
        <div class="card-header bg-light">
          <strong>就业信息</strong>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-4 mb-3">
              <label class="text-muted small">就业状态</label>
              <div>{{ info.employ_status }}</div>
            </div>
            <div class="col-md-4 mb-3">
              <label class="text-muted small">薪资区间</label>
              <div>{{ info.salary_range || '-' }}</div>
            </div>
            <div class="col-md-4 mb-3" v-if="info.company_name">
              <label class="text-muted small">就业单位</label>
              <div>{{ info.company_name }}</div>
            </div>
            <div class="col-md-4 mb-3" v-if="info.industry">
              <label class="text-muted small">行业</label>
              <div>{{ info.industry }}</div>
            </div>
            <div class="col-md-4 mb-3" v-if="info.province">
              <label class="text-muted small">就业省份</label>
              <div>{{ info.province }}</div>
            </div>
            <div class="col-md-4 mb-3" v-if="info.city">
              <label class="text-muted small">就业城市</label>
              <div>{{ info.city }}</div>
            </div>
            <div class="col-md-4 mb-3" v-if="info.is_major_matched !== undefined">
              <label class="text-muted small">专业对口</label>
              <div>{{ info.is_major_matched ? '是' : '否' }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 审核意见 -->
      <div v-if="info?.audit_comment" class="card mb-4 border-warning">
        <div class="card-header bg-warning text-dark">
          <strong>审核意见</strong>
        </div>
        <div class="card-body">
          <p class="mb-0">{{ info.audit_comment }}</p>
          <small class="text-muted" v-if="info.counselor_audit_time">
            审核时间：{{ formatDate(info.counselor_audit_time) }}
          </small>
        </div>
      </div>

      <!-- 审核操作 -->
      <div v-if="info?.audit_status === 'submitted'" class="card mb-4">
        <div class="card-header bg-primary text-white">
          <strong>审核操作</strong>
        </div>
        <div class="card-body">
          <div class="mb-3">
            <label class="form-label">审核意见</label>
            <textarea v-model="comment" class="form-control" rows="3"
                      placeholder="请输入审核意见（必填）"></textarea>
          </div>
          <div class="d-flex gap-2">
            <button @click="handleAudit('approve')" class="btn btn-success" :disabled="auditing">
              {{ auditing ? '处理中...' : '通过' }}
            </button>
            <button @click="handleAudit('reject')" class="btn btn-danger" :disabled="auditing">
              {{ auditing ? '处理中...' : '退回' }}
            </button>
            <button @click="$router.back()" class="btn btn-secondary ms-auto">
              返回
            </button>
          </div>
        </div>
      </div>

      <div v-else class="text-center">
        <button @click="$router.back()" class="btn btn-secondary">
          返回
        </button>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { getCounselorReviewDetail, auditEmployment } from '@/api/counselor'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const auditing = ref(false)
const info = ref(null)
const comment = ref('')

async function loadDetail() {
  loading.value = true
  try {
    const res = await getCounselorReviewDetail(route.params.id)
    if (res.success) {
      info.value = res.data
    }
  } catch (e) {
    console.error('加载失败', e)
  } finally {
    loading.value = false
  }
}

async function handleAudit(action) {
  if (!comment.value.trim()) {
    alert('请输入审核意见')
    return
  }

  if (!confirm(`确认${action === 'approve' ? '通过' : '退回'}该学生的就业信息？`)) {
    return
  }

  auditing.value = true
  try {
    const res = await auditEmployment(info.value.id, action, comment.value)
    if (res.success) {
      alert('审核成功')
      router.push('/counselor/review')
    } else {
      alert(res.message || '审核失败')
    }
  } catch (e) {
    console.error('审核失败', e)
    alert('审核失败，请重试')
  } finally {
    auditing.value = false
  }
}

function getAuditStatusText(status) {
  const map = {
    submitted: '待审核',
    counselor_approved: '已通过',
    counselor_rejected: '已退回',
    approved: '终审通过'
  }
  return map[status] || status
}

function getAuditStatusClass(status) {
  const map = {
    submitted: 'badge bg-warning',
    counselor_approved: 'badge bg-success',
    counselor_rejected: 'badge bg-danger',
    approved: 'badge bg-success'
  }
  return map[status] || 'badge bg-secondary'
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(loadDetail)
</script>
