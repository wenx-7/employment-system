<!--
===================================================
学生就业信息录入页面
---------------------------------------------------
作用：学生填写/编辑就业信息并提交审核
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container" style="max-width: 800px;">
      <h4 class="mb-4"> 就业信息录入</h4>

      <!-- 审核状态提示 -->
      <div v-if="info && info.audit_status !== 'draft'" class="alert"
           :class="statusClass">
        当前状态：{{ statusText }}
        <span v-if="info.audit_comment">
          | 审核意见：{{ info.audit_comment }}
        </span>
      </div>

      <form @submit.prevent="handleSave" class="card p-4">
        <!-- 基本信息 -->
        <h6 class="text-primary mb-3">基本信息</h6>
        <div class="row mb-3">
          <div class="col-md-4">
            <label class="form-label">学号</label>
            <input v-model="form.student_id" class="form-control" required />
          </div>
          <div class="col-md-4">
            <label class="form-label">姓名</label>
            <input v-model="form.name" class="form-control" required />
          </div>
          <div class="col-md-4">
            <label class="form-label">性别</label>
            <select v-model="form.gender" class="form-select">
              <option>男</option>
              <option>女</option>
            </select>
          </div>
        </div>
        <div class="row mb-3">
          <div class="col-md-4">
            <label class="form-label">学院</label>
            <input v-model="form.college" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label">专业</label>
            <input v-model="form.major" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label">班级</label>
            <input v-model="form.class_name" class="form-control" />
          </div>
        </div>

        <!-- 就业信息 -->
        <h6 class="text-primary mb-3 mt-4">就业信息</h6>
        <div class="row mb-3">
          <div class="col-md-6">
            <label class="form-label">就业状态</label>
            <select v-model="form.employ_status" class="form-select">
              <option>已就业</option>
              <option>待就业</option>
              <option>升学</option>
              <option>自主创业</option>
              <option>参军入伍</option>
              <option>暂不就业</option>
            </select>
          </div>
          <div class="col-md-6">
            <label class="form-label">薪资区间</label>
            <select v-model="form.salary_range" class="form-select">
              <option>4K 以下</option>
              <option>4K-6K</option>
              <option>6K-10K</option>
              <option>10K 以上</option>
            </select>
          </div>
        </div>

        <div v-if="form.employ_status === '已就业'">
          <div class="row mb-3">
            <div class="col-md-6">
              <label class="form-label">就业单位</label>
              <input v-model="form.company_name" class="form-control" />
            </div>
            <div class="col-md-6">
              <label class="form-label">行业</label>
              <select v-model="form.industry" class="form-select">
                <option>IT 互联网</option>
                <option>教育培训</option>
                <option>金融</option>
                <option>制造业</option>
                <option>政府机关</option>
                <option>医疗健康</option>
                <option>建筑工程</option>
                <option>传媒文化</option>
                <option>商贸零售</option>
                <option>农林牧渔</option>
              </select>
            </div>
          </div>
          <div class="row mb-3">
            <div class="col-md-4">
              <label class="form-label">就业省份</label>
              <input v-model="form.province" class="form-control" />
            </div>
            <div class="col-md-4">
              <label class="form-label">就业城市</label>
              <input v-model="form.city" class="form-control" />
            </div>
            <div class="col-md-4">
              <label class="form-label">是否专业对口</label>
              <select v-model="form.is_major_matched" class="form-select">
                <option :value="true">是</option>
                <option :value="false">否</option>
              </select>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="d-flex gap-2 mt-4">
          <button type="submit" class="btn btn-secondary" :disabled="saving">
            保存草稿
          </button>
          <button type="button" class="btn btn-primary"
                  @click="handleSubmit" :disabled="saving"
                  v-if="canSubmit">
            提交审核
          </button>
        </div>
      </form>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { getMyInfo, saveInfo, submitReview } from '@/api/student'

const info = ref(null)
const saving = ref(false)

const form = reactive({
  student_id: '', name: '', gender: '男',
  college: '', major: '', class_name: '',
  graduation_year: new Date().getFullYear(),
  employ_status: '已就业', company_name: '', company_type: '',
  industry: '', job_title: '', province: '', city: '',
  salary_range: '4K-6K', is_major_matched: true,
  further_education: '', other_description: ''
})

const canSubmit = computed(() =>
  !info.value || ['draft', 'counselor_rejected', 'dept_rejected'].includes(info.value.audit_status)
)

const statusText = computed(() => {
  const map = {
    draft: '草稿', submitted: '已提交，等待辅导员审核',
    counselor_approved: '辅导员已通过，等待终审',
    counselor_rejected: '辅导员已退回，请修改后重新提交',
    approved: '已通过终审', dept_rejected: '终审退回，请修改'
  }
  return map[info.value?.audit_status] || ''
})

const statusClass = computed(() => {
  const s = info.value?.audit_status
  if (s === 'approved') return 'alert-success'
  if (s?.includes('rejected')) return 'alert-warning'
  return 'alert-info'
})

onMounted(async () => {
  const res = await getMyInfo()
  if (res.success && res.data) {
    info.value = res.data
    Object.keys(form).forEach(k => {
      if (res.data[k] !== undefined && res.data[k] !== null) {
        form[k] = res.data[k]
      }
    })
  }
})

async function handleSave() {
  saving.value = true
  try {
    const res = await saveInfo(form)
    if (res.success) {
      info.value = res.data
      alert('保存成功')
    } else {
      alert(res.message)
    }
  } finally { saving.value = false }
}

async function handleSubmit() {
  if (!confirm('确认提交审核？提交后无法修改。')) return
  saving.value = true
  try {
    const res = await submitReview()
    if (res.success) {
      info.value = res.data
      alert('提交成功，等待辅导员审核')
    } else {
      alert(res.message)
    }
  } finally { saving.value = false }
}
</script>
