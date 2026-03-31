<!--
===================================================
数据备份与恢复页面
---------------------------------------------------
作用：管理系统数据备份和恢复
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4">
        <i class="bi bi-cloud-arrow-up-down"></i> 数据备份与恢复
      </h4>

      <!-- 数据备份 -->
      <div class="card mb-4">
        <div class="card-header bg-success text-white">
          <strong><i class="bi bi-download"></i> 数据备份</strong>
        </div>
        <div class="card-body">
          <div class="alert alert-info">
            <i class="bi bi-info-circle"></i>
            <strong>说明：</strong>
            <p class="mb-0 mt-2">
              备份将导出所有数据（用户、就业信息、数据字典等）为 JSON 文件。
              建议定期备份，以防止数据丢失。
            </p>
          </div>

          <div class="d-grid gap-2" style="max-width: 400px;">
            <button @click="backupData" class="btn btn-success btn-lg" :disabled="backingUp">
              <i class="bi bi-download"></i> 
              {{ backingUp ? '备份中...' : '下载备份' }}
            </button>
          </div>

          <div v-if="backupResult" :class="['alert', backupResult.success ? 'alert-success' : 'alert-danger']">
            <i :class="backupResult.success ? 'bi bi-check-circle' : 'bi bi-x-circle'"></i>
            {{ backupResult.message }}
          </div>
        </div>
      </div>

      <!-- 数据恢复 -->
      <div class="card mb-4">
        <div class="card-header bg-danger text-white">
          <strong><i class="bi bi-arrow-counterclockwise"></i> 数据恢复</strong>
        </div>
        <div class="card-body">
          <div class="alert alert-danger">
            <i class="bi bi-exclamation-triangle"></i>
            <strong>警告：</strong>
            <p class="mb-0 mt-2">
              数据恢复将<b>覆盖所有现有数据</b>！此操作不可逆，请谨慎使用。
              恢复前建议先备份当前数据。
            </p>
          </div>

          <div class="mb-3">
            <label class="form-label">选择备份文件（JSON 格式）</label>
            <input 
              type="file" 
              @change="handleFileSelect" 
              class="form-control" 
              accept=".json"
              :disabled="restoring"
            />
          </div>

          <div class="mb-3">
            <div class="form-check">
              <input 
                v-model="confirmRestore" 
                type="checkbox" 
                class="form-check-input"
                id="confirmRestore"
                :disabled="restoring"
              />
              <label class="form-check-label" for="confirmRestore">
                我已了解风险，确认要恢复数据
              </label>
            </div>
          </div>

          <div class="d-grid gap-2" style="max-width: 400px;">
            <button 
              @click="restoreData" 
              class="btn btn-danger btn-lg"
              :disabled="!selectedFile || !confirmRestore || restoring"
            >
              <i class="bi bi-arrow-counterclockwise"></i> 
              {{ restoring ? '恢复中...' : '开始恢复' }}
            </button>
          </div>

          <div v-if="restoreResult" :class="['alert', restoreResult.success ? 'alert-success' : 'alert-danger']">
            <i :class="restoreResult.success ? 'bi bi-check-circle' : 'bi bi-x-circle'"></i>
            {{ restoreResult.message }}
          </div>
        </div>
      </div>

      <!-- 备份历史 -->
      <div class="card mb-4">
        <div class="card-header bg-light">
          <strong><i class="bi bi-clock-history"></i> 备份建议</strong>
        </div>
        <div class="card-body">
          <h6>备份频率建议：</h6>
          <ul>
            <li><strong>每日备份：</strong>业务高峰期建议每天备份</li>
            <li><strong>每周备份：</strong>正常使用期间每周备份一次</li>
            <li><strong>每月备份：</strong>数据变化较少时每月备份</li>
            <li><strong>操作前备份：</strong>进行批量导入、系统升级等操作前必须备份</li>
          </ul>

          <h6 class="mt-4">备份文件存储：</h6>
          <ul>
            <li>建议将备份文件下载到本地保存</li>
            <li>可以存储在云盘、移动硬盘等安全位置</li>
            <li>建议保留多个历史版本的备份文件</li>
          </ul>

          <h6 class="mt-4">恢复注意事项：</h6>
          <ul>
            <li>恢复操作会清空当前所有数据，请提前备份</li>
            <li>恢复过程中不要关闭浏览器或刷新页面</li>
            <li>恢复完成后建议检查关键数据是否完整</li>
            <li>如有异常请立即联系技术支持</li>
          </ul>
        </div>
      </div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { backupData as backupDataApi, restoreData as restoreDataApi } from '@/api/admin'

const backingUp = ref(false)
const restoring = ref(false)
const selectedFile = ref(null)
const confirmRestore = ref(false)
const backupResult = ref(null)
const restoreResult = ref(null)

function handleFileSelect(event) {
  selectedFile.value = event.target.files[0]
  restoreResult.value = null
}

async function backupData() {
  backingUp.value = true
  try {
    const res = await backupDataApi()
    
    // 创建下载链接
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5)
    link.setAttribute('download', `backup_${timestamp}.json`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    
    backupResult.value = {
      success: true,
      message: '备份文件下载成功'
    }
  } catch (e) {
    console.error('备份失败', e)
    backupResult.value = {
      success: false,
      message: '备份失败：' + (e.message || '未知错误')
    }
  } finally {
    backingUp.value = false
  }
}

async function restoreData() {
  if (!selectedFile.value) {
    alert('请选择备份文件')
    return
  }

  if (!confirm('确认要恢复数据吗？此操作将覆盖所有现有数据！')) {
    return
  }

  restoring.value = true
  try {
    const res = await restoreDataApi(selectedFile.value)
    restoreResult.value = res.data
    if (res.success) {
      alert('数据恢复成功！建议重新登录系统。')
      selectedFile.value = null
      confirmRestore.value = false
      document.querySelector('input[type="file"]').value = ''
    }
  } catch (e) {
    console.error('恢复失败', e)
    restoreResult.value = {
      success: false,
      message: '恢复失败：' + (e.message || '未知错误')
    }
  } finally {
    restoring.value = false
  }
}
</script>

<style scoped>
.form-check-label {
  font-weight: 500;
}
</style>
