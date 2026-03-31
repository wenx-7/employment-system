<!--
===================================================
学生审核进度查询页面
---------------------------------------------------
作用：展示学生就业信息的审核进度和审核意见
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container" style="max-width: 800px;">
      <h4 class="mb-4"> 审核进度查询</h4>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
        <p class="mt-3">加载进度信息...</p>
      </div>

      <div v-else-if="info" class="card">
        <div class="card-header bg-light">
          <strong>基本信息</strong>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="text-muted small">学号</label>
              <div>{{ info.student_id }}</div>
            </div>
            <div class="col-md-6 mb-3">
              <label class="text-muted small">姓名</label>
              <div>{{ info.name }}</div>
            </div>
            <div class="col-md-6 mb-3">
              <label class="text-muted small">学院</label>
              <div>{{ info.college }}</div>
            </div>
            <div class="col-md-6 mb-3">
              <label class="text-muted small">专业</label>
              <div>{{ info.major }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 审核进度时间轴 -->
      <div class="card mt-4">
        <div class="card-header bg-light">
          <strong>审核进度</strong>
        </div>
        <div class="card-body">
          <div class="timeline">
            <!-- 提交节点 -->
            <div class="timeline-item" :class="{ active: true, completed: isSubmitted }">
              <div class="timeline-marker">
                <i v-if="isSubmitted" class="bi bi-check"></i>
                <span v-else>1</span>
              </div>
              <div class="timeline-content">
                <h6>提交审核</h6>
                <p v-if="info?.submit_time" class="text-muted small">
                  {{ formatDate(info.submit_time) }}
                </p>
                <p v-else class="text-muted small">暂未提交</p>
              </div>
            </div>

            <!-- 辅导员初审节点 -->
            <div class="timeline-item" :class="{ active: isCounselorReviewed, completed: isCounselorApproved }">
              <div class="timeline-marker">
                <i v-if="isCounselorApproved" class="bi bi-check"></i>
                <i v-else-if="isCounselorRejected" class="bi bi-x"></i>
                <span v-else>2</span>
              </div>
              <div class="timeline-content">
                <h6>辅导员初审</h6>
                <p v-if="info?.counselor_audit_time" class="text-muted small">
                  {{ formatDate(info.counselor_audit_time) }}
                </p>
                <div v-if="isCounselorRejected && info.audit_comment" class="alert alert-warning mt-2">
                  <small>审核意见：{{ info.audit_comment }}</small>
                </div>
              </div>
            </div>

            <!-- 院系终审节点 -->
            <div class="timeline-item" :class="{ active: isDeptReviewed, completed: isApproved }">
              <div class="timeline-marker">
                <i v-if="isApproved" class="bi bi-check"></i>
                <i v-else-if="isDeptRejected" class="bi bi-x"></i>
                <span v-else>3</span>
              </div>
              <div class="timeline-content">
                <h6>院系终审</h6>
                <p v-if="info?.dept_audit_time" class="text-muted small">
                  {{ formatDate(info.dept_audit_time) }}
                </p>
                <div v-if="isDeptRejected && info.audit_comment" class="alert alert-warning mt-2">
                  <small>审核意见：{{ info.audit_comment }}</small>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 当前状态提示 -->
      <div v-if="info" :class="['alert', 'mt-4', statusClass]">
        <h6 class="alert-heading">当前状态：{{ statusText }}</h6>
        <hr v-if="info.audit_comment">
        <p v-if="info.audit_comment" class="mb-0">
          <strong>审核意见：</strong>{{ info.audit_comment }}
        </p>
      </div>

      <!-- 操作按钮 -->
      <div v-if="canEdit" class="mt-4">
        <button @click="$router.push('/student/info')" class="btn btn-primary">
          修改信息
        </button>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { getMyInfo } from '@/api/student'

const info = ref(null)
const loading = ref(true)

const isSubmitted = computed(() => 
  info.value?.audit_status && !['draft'].includes(info.value.audit_status)
)

const isCounselorReviewed = computed(() =>
  info.value?.audit_status && ['counselor_approved', 'counselor_rejected', 'approved', 'dept_rejected'].includes(info.value.audit_status)
)

const isCounselorApproved = computed(() =>
  info.value?.audit_status === 'counselor_approved' || info.value?.audit_status === 'approved'
)

const isCounselorRejected = computed(() =>
  info.value?.audit_status === 'counselor_rejected'
)

const isDeptReviewed = computed(() =>
  info.value?.audit_status && ['approved', 'dept_rejected'].includes(info.value.audit_status)
)

const isApproved = computed(() =>
  info.value?.audit_status === 'approved'
)

const isDeptRejected = computed(() =>
  info.value?.audit_status === 'dept_rejected'
)

const canEdit = computed(() =>
  !info.value || ['draft', 'counselor_rejected', 'dept_rejected'].includes(info.value.audit_status)
)

const statusText = computed(() => {
  const map = {
    draft: '草稿',
    submitted: '已提交，等待辅导员审核',
    counselor_approved: '辅导员已通过，等待院系终审',
    counselor_rejected: '辅导员已退回，请修改后重新提交',
    approved: '已通过终审',
    dept_rejected: '终审退回，请修改'
  }
  return map[info.value?.audit_status] || '未知状态'
})

const statusClass = computed(() => {
  const s = info.value?.audit_status
  if (s === 'approved') return 'alert-success'
  if (s?.includes('rejected')) return 'alert-warning'
  return 'alert-info'
})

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

onMounted(async () => {
  try {
    const res = await getMyInfo()
    if (res.success && res.data) {
      info.value = res.data
    }
  } catch (e) {
    console.error('加载失败', e)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.timeline {
  position: relative;
  padding-left: 30px;
}
.timeline::before {
  content: '';
  position: absolute;
  left: 10px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #e0e0e0;
}
.timeline-item {
  position: relative;
  margin-bottom: 30px;
}
.timeline-marker {
  position: absolute;
  left: -30px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #fff;
  border: 2px solid #0d6efd;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: bold;
  color: #0d6efd;
}
.timeline-item.completed .timeline-marker {
  background: #0d6efd;
  color: #fff;
}
.timeline-item.active .timeline-marker {
  box-shadow: 0 0 0 4px rgba(13, 110, 253, 0.2);
}
.timeline-content h6 {
  margin: 0 0 5px 0;
  font-size: 15px;
}
.timeline-content p {
  margin: 0;
  font-size: 13px;
}
</style>
