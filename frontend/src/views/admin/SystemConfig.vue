<!--
===================================================
系统配置页面
---------------------------------------------------
作用：管理系统基础配置和 AI 参数设置
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container" style="max-width: 800px;">
      <h4 class="mb-4"> 系统配置</h4>

      <!-- 基础配置 -->
      <div class="card mb-4">
        <div class="card-header">
          <strong><i class="bi bi-gear"></i> 基础配置</strong>
        </div>
        <div class="card-body">
          <div class="mb-3">
            <label class="form-label">系统名称</label>
            <input v-model="config.system_name" class="form-control" />
          </div>
          <div class="mb-3">
            <label class="form-label">学校名称</label>
            <input v-model="config.school_name" class="form-control" />
          </div>
          <div class="mb-3">
            <label class="form-label">技术支持</label>
            <input v-model="config.tech_support" class="form-control" />
          </div>
          <button @click="saveBaseConfig" class="btn btn-primary" :disabled="savingBase">
            {{ savingBase ? '保存中...' : '保存基础配置' }}
          </button>
        </div>
      </div>

      <!-- AI 配置 -->
      <div class="card mb-4">
        <div class="card-header">
          <strong><i class="bi bi-robot"></i> AI 大模型配置</strong>
        </div>
        <div class="card-body">
          <div class="mb-3">
            <label class="form-label">AI API 地址</label>
            <input v-model="config.ai_api_url" class="form-control" 
                   placeholder="例如：https://api.openai.com/v1/chat/completions" />
            <small class="text-muted">留空则使用本地规则引擎进行智能分析</small>
          </div>
          <div class="mb-3">
            <label class="form-label">AI API Key</label>
            <input v-model="config.ai_api_key" type="password" class="form-control" 
                   placeholder="输入您的 API Key" />
          </div>
          <div class="mb-3">
            <label class="form-label">AI 模型名称</label>
            <input v-model="config.ai_model" class="form-control" 
                   placeholder="例如：gpt-3.5-turbo" />
          </div>
          <button @click="saveAIConfig" class="btn btn-primary" :disabled="savingAI">
            {{ savingAI ? '保存中...' : '保存 AI 配置' }}
          </button>
        </div>
      </div>

      <!-- 数据字典管理 -->
      <div class="card mb-4">
        <div class="card-header d-flex justify-content-between align-items-center">
          <strong><i class="bi bi-list-ul"></i> 数据字典管理</strong>
          <button @click="showNewDialog" class="btn btn-sm btn-primary">
            <i class="bi bi-plus-lg"></i> 新增字典项
          </button>
        </div>
        <div class="card-body">
          <table class="table table-sm">
            <thead>
              <tr>
                <th>字典类型</th>
                <th>字典值</th>
                <th>显示标签</th>
                <th>排序</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in dictionaries" :key="item.id">
                <td>{{ item.dict_type }}</td>
                <td>{{ item.dict_key }}</td>
                <td>{{ item.dict_value }}</td>
                <td>{{ item.sort_order }}</td>
                <td>
                  <button @click="showEditDialog(item)" class="btn btn-sm btn-outline-primary me-2">编辑</button>
                  <button @click="handleDelete(item)" class="btn btn-sm btn-outline-danger">删除</button>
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

      <!-- 编辑对话框 -->
      <div v-if="editDialog" class="modal fade show d-block" tabindex="-1">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">编辑字典项</h5>
              <button @click="editDialog = false" type="button" class="btn-close"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">字典类型</label>
                <input v-model="editForm.dict_type" class="form-control" disabled />
              </div>
              <div class="mb-3">
                <label class="form-label">字典键</label>
                <input v-model="editForm.dict_key" class="form-control" />
              </div>
              <div class="mb-3">
                <label class="form-label">字典值</label>
                <input v-model="editForm.dict_value" class="form-control" />
              </div>
              <div class="mb-3">
                <label class="form-label">排序</label>
                <input v-model.number="editForm.sort_order" type="number" class="form-control" />
              </div>
            </div>
            <div class="modal-footer">
              <button @click="editDialog = false" class="btn btn-secondary">取消</button>
              <button @click="saveEdit" class="btn btn-primary">保存</button>
            </div>
          </div>
        </div>
      </div>

      <!-- 新增对话框 -->
      <div v-if="newDialog" class="modal fade show d-block" tabindex="-1">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">新增字典项</h5>
              <button @click="newDialog = false" type="button" class="btn-close"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">字典类型</label>
                <input v-model="editForm.dict_type" class="form-control" placeholder="如：employ_status" />
              </div>
              <div class="mb-3">
                <label class="form-label">字典键</label>
                <input v-model="editForm.dict_key" class="form-control" placeholder="如：employed" />
              </div>
              <div class="mb-3">
                <label class="form-label">字典值</label>
                <input v-model="editForm.dict_value" class="form-control" placeholder="如：已就业" />
              </div>
              <div class="mb-3">
                <label class="form-label">排序</label>
                <input v-model.number="editForm.sort_order" type="number" class="form-control" value="0" />
              </div>
            </div>
            <div class="modal-footer">
              <button @click="newDialog = false" class="btn btn-secondary">取消</button>
              <button @click="saveNew" class="btn btn-primary">创建</button>
            </div>
          </div>
        </div>
      </div>

      <div v-if="editDialog || newDialog" class="modal-backdrop fade show"></div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import Pagination from '@/components/Pagination.vue'
import { getSystemConfig, updateSystemConfig, getDictionaries, createDictionary, updateDictionary, deleteDictionary } from '@/api/admin'

const savingBase = ref(false)
const savingAI = ref(false)

const config = reactive({
  system_name: '毕业生就业管理系统',
  school_name: '楚雄师范学院',
  tech_support: '信息中心',
  ai_api_url: '',
  ai_api_key: '',
  ai_model: 'gpt-3.5-turbo'
})

const dictionaries = ref([])

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0,
  pages: 0
})

const paginatedDictionaries = computed(() => {
  return dictionaries.value
})

function handlePageChange({ page, size }) {
  if (page) {
    pagination.page = page
  }
  if (size) {
    pagination.size = size
    pagination.page = 1 // 改变每页数量时重置到第一页
  }
  loadDictionaries()
}

async function loadConfig() {
  try {
    const res = await getSystemConfig()
    if (res.success && res.data) {
      config.system_name = res.data.system_name || config.system_name
      config.school_name = res.data.school_name || config.school_name
      config.tech_support = res.data.tech_support || config.tech_support
      config.ai_api_url = res.data.ai_api_url || ''
      config.ai_api_key = res.data.ai_api_key || ''
      config.ai_model = res.data.ai_model || 'gpt-3.5-turbo'
    }
  } catch (e) {
    console.error('加载配置失败', e)
  }
}

async function loadDictionaries() {
  try {
    const res = await getDictionaries({ page: pagination.page, size: pagination.size })
    if (res.success) {
      dictionaries.value = res.data.items || []
      pagination.total = res.data.total || 0
      pagination.pages = Math.ceil(pagination.total / pagination.size) || 0
    }
  } catch (e) {
    console.error('加载字典失败', e)
  }
}

async function saveBaseConfig() {
  savingBase.value = true
  try {
    const res = await updateSystemConfig({
      system_name: config.system_name,
      school_name: config.school_name,
      tech_support: config.tech_support
    })
    if (res.success) {
      alert('基础配置保存成功')
      loadConfig()
    } else {
      alert(res.message || '保存失败')
    }
  } catch (e) {
    console.error('保存失败', e)
    alert('保存失败：' + (e.message || '未知错误'))
  } finally {
    savingBase.value = false
  }
}

async function saveAIConfig() {
  savingAI.value = true
  try {
    const res = await updateSystemConfig({
      ai_api_url: config.ai_api_url,
      ai_api_key: config.ai_api_key,
      ai_model: config.ai_model
    })
    if (res.success) {
      alert('AI 配置保存成功')
      loadConfig()
    } else {
      alert(res.message || '保存失败')
    }
  } catch (e) {
    console.error('保存失败', e)
    alert('保存失败：' + (e.message || '未知错误'))
  } finally {
    savingAI.value = false
  }
}

// 字典编辑功能
const editingItem = ref(null)
const editDialog = ref(false)
const newDialog = ref(false)
const editForm = reactive({
  dict_type: '',
  dict_key: '',
  dict_value: '',
  sort_order: 0
})

function showEditDialog(item) {
  editingItem.value = item
  editForm.dict_type = item.dict_type
  editForm.dict_key = item.dict_key
  editForm.dict_value = item.dict_value
  editForm.sort_order = item.sort_order
  editDialog.value = true
}

function showNewDialog() {
  editForm.dict_type = ''
  editForm.dict_key = ''
  editForm.dict_value = ''
  editForm.sort_order = 0
  newDialog.value = true
}

async function saveEdit() {
  try {
    const res = await updateDictionary(editingItem.value.id, {
      dict_key: editForm.dict_key,
      dict_value: editForm.dict_value,
      sort_order: editForm.sort_order
    })
    if (res.success) {
      alert('更新成功')
      editDialog.value = false
      loadDictionaries()
    } else {
      alert(res.message || '更新失败')
    }
  } catch (e) {
    alert('更新失败：' + (e.message || '未知错误'))
  }
}

async function saveNew() {
  try {
    const res = await createDictionary(editForm)
    if (res.success) {
      alert('创建成功')
      newDialog.value = false
      loadDictionaries()
    } else {
      alert(res.message || '创建失败')
    }
  } catch (e) {
    alert('创建失败：' + (e.message || '未知错误'))
  }
}

async function handleDelete(item) {
  if (!confirm(`确认删除字典项 "${item.dict_label}"？`)) return
  
  try {
    const res = await deleteDictionary(item.id)
    if (res.success) {
      alert('删除成功')
      loadDictionaries()
    } else {
      alert(res.message || '删除失败')
    }
  } catch (e) {
    alert('删除失败：' + (e.message || '未知错误'))
  }
}

onMounted(() => {
  loadConfig()
  loadDictionaries()
})
</script>

<style scoped>
/* Add your styles here if needed */
</style>
