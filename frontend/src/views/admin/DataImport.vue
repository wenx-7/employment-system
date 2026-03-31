<!--
===================================================
数据导入页面
---------------------------------------------------
作用：批量导入学生和就业数据
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4">
        <i class="bi bi-upload"></i> 数据导入
      </h4>

      <!-- 导入学生信息 -->
      <div class="card mb-4">
        <div class="card-header bg-primary text-white">
          <strong><i class="bi bi-person-plus"></i> 批量导入学生信息</strong>
        </div>
        <div class="card-body">
          <div class="alert alert-info">
            <i class="bi bi-info-circle"></i>
            <strong>说明：</strong>
            <ul class="mb-0 mt-2">
              <li>仅支持 Excel 2007+ 格式（.xlsx）</li>
              <li>必填字段：学号、姓名</li>
              <li>默认密码：学号后 6 位</li>
              <li>重复的学号将自动跳过</li>
            </ul>
          </div>

          <div class="mb-3">
            <label class="form-label">选择 Excel 文件</label>
            <input 
              type="file" 
              @change="handleStudentImport" 
              class="form-control" 
              accept=".xlsx"
              :disabled="importing"
            />
          </div>

          <div class="mb-3">
            <button @click="downloadStudentTemplate" class="btn btn-outline-primary me-2">
              <i class="bi bi-download"></i> 下载学生模板
            </button>
            <button 
              @click="importStudentFile" 
              class="btn btn-primary"
              :disabled="!selectedStudentFile || importing"
            >
              <i class="bi bi-upload"></i> 
              {{ importing ? '导入中...' : '开始导入' }}
            </button>
          </div>

          <div v-if="importResult" :class="['alert', importResult.success ? 'alert-success' : 'alert-danger']">
            <i :class="importResult.success ? 'bi bi-check-circle' : 'bi bi-x-circle'"></i>
            {{ importResult.message }}
            <ul v-if="importResult.errors && importResult.errors.length > 0">
              <li v-for="(error, idx) in importResult.errors" :key="idx">{{ error }}</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- 导入就业数据 -->
      <div class="card mb-4">
        <div class="card-header bg-success text-white">
          <strong><i class="bi bi-briefcase"></i> 批量导入就业数据</strong>
        </div>
        <div class="card-body">
          <div class="alert alert-info">
            <i class="bi bi-info-circle"></i>
            <strong>说明：</strong>
            <ul class="mb-0 mt-2">
              <li>仅支持 Excel 2007+ 格式（.xlsx）</li>
              <li>必填字段：学号、姓名、就业状态</li>
              <li>学号必须已存在于系统中</li>
              <li>已有就业记录的学生将自动跳过</li>
            </ul>
          </div>

          <div class="mb-3">
            <label class="form-label">选择 Excel 文件</label>
            <input 
              type="file" 
              @change="handleEmploymentImport" 
              class="form-control" 
              accept=".xlsx"
              :disabled="importing"
            />
          </div>

          <div class="mb-3">
            <button @click="downloadEmploymentTemplate" class="btn btn-outline-success me-2">
              <i class="bi bi-download"></i> 下载就业模板
            </button>
            <button 
              @click="importEmploymentData" 
              class="btn btn-success"
              :disabled="!selectedEmploymentFile || importing"
            >
              <i class="bi bi-upload"></i> 
              {{ importing ? '导入中...' : '开始导入' }}
            </button>
          </div>

          <div v-if="employmentImportResult" :class="['alert', employmentImportResult.success ? 'alert-success' : 'alert-danger']">
            <i :class="employmentImportResult.success ? 'bi bi-check-circle' : 'bi bi-x-circle'"></i>
            {{ employmentImportResult.message }}
            <ul v-if="employmentImportResult.errors && employmentImportResult.errors.length > 0">
              <li v-for="(error, idx) in employmentImportResult.errors" :key="idx">{{ error }}</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- 导入说明 -->
      <div class="card mb-4">
        <div class="card-header bg-light">
          <strong><i class="bi bi-book"></i> 导入说明</strong>
        </div>
        <div class="card-body">
          <h6>导入流程：</h6>
          <ol>
            <li>下载对应的 Excel 模板</li>
            <li>按照模板格式填写数据</li>
            <li>上传填写好的 Excel 文件</li>
            <li>点击"开始导入"按钮</li>
            <li>等待导入完成，查看导入结果</li>
          </ol>

          <h6 class="mt-4">注意事项：</h6>
          <ul>
            <li>请确保 Excel 文件格式正确</li>
            <li>大量数据导入可能需要较长时间，请耐心等待</li>
            <li>导入过程中请不要关闭页面</li>
            <li>导入失败时请查看错误信息并修正后重新上传</li>
          </ul>
        </div>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { importStudents, importEmployment } from '@/api/admin'

const importing = ref(false)
const selectedStudentFile = ref(null)
const selectedEmploymentFile = ref(null)
const importResult = ref(null)
const employmentImportResult = ref(null)

function handleStudentImport(event) {
  selectedStudentFile.value = event.target.files[0]
  importResult.value = null
}

function handleEmploymentImport(event) {
  selectedEmploymentFile.value = event.target.files[0]
  employmentImportResult.value = null
}

async function importStudentFile() {
  if (!selectedStudentFile.value) {
    alert('请选择文件')
    return
  }

  importing.value = true
  try {
    const res = await importStudents(selectedStudentFile.value)
    importResult.value = res.data
    if (res.success) {
      alert(`成功导入 ${res.data.count} 条学生信息`)
      selectedStudentFile.value = null
      document.querySelector('input[type="file"]').value = ''
    }
  } catch (e) {
    console.error('导入失败', e)
    importResult.value = {
      success: false,
      message: '导入失败：' + (e.message || '未知错误')
    }
  } finally {
    importing.value = false
  }
}

async function importEmploymentData() {
  if (!selectedEmploymentFile.value) {
    alert('请选择文件')
    return
  }

  importing.value = true
  try {
    const res = await importEmployment(selectedEmploymentFile.value)
    employmentImportResult.value = res.data
    if (res.success) {
      alert(`成功导入 ${res.data.count} 条就业数据`)
      selectedEmploymentFile.value = null
      document.querySelectorAll('input[type="file"]')[1].value = ''
    }
  } catch (e) {
    console.error('导入失败', e)
    employmentImportResult.value = {
      success: false,
      message: '导入失败：' + (e.message || '未知错误')
    }
  } finally {
    importing.value = false
  }
}

function downloadStudentTemplate() {
  // 创建模板 Excel 文件（简单示例）
  const data = [
    ['学号', '姓名', '性别', '学院', '专业', '班级', '联系电话', '邮箱', '毕业年份'],
    ['2020001', '张三', '男', '数学与计算机科学学院', '计算机科学与技术', '2020 级 1 班', '13800138000', '2020001@cxnu.edu.cn', '2024'],
    ['2020002', '李四', '女', '经济与管理学院', '工商管理', '2020 级 2 班', '13800138001', '2020002@cxnu.edu.cn', '2024']
  ]
  
  // 实际应该生成 Excel 文件下载，这里简化为提示
  alert('模板下载功能需要后端支持，请联系管理员获取模板文件')
}

function downloadEmploymentTemplate() {
  alert('模板下载功能需要后端支持，请联系管理员获取模板文件')
}
</script>

<style scoped>
.alert ul {
  margin-top: 0.5rem;
  margin-bottom: 0;
}
</style>
