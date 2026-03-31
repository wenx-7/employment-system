<!--
===================================================
系统用户管理页面
---------------------------------------------------
作用：管理所有用户账号，支持增删改查
===================================================
-->
<template>
  <DefaultLayout>
    <div class="container-fluid">
      <h4 class="mb-4"> 用户管理</h4>

      <!-- 筛选栏 -->
      <div class="card mb-4">
        <div class="card-body">
          <div class="row g-3">
            <div class="col-md-3">
              <input v-model="filters.username" class="form-control" placeholder="用户名/学号" />
            </div>
            <div class="col-md-3">
              <input v-model="filters.real_name" class="form-control" placeholder="真实姓名" />
            </div>
            <div class="col-md-3">
              <select v-model="filters.role" class="form-select">
                <option value="">全部角色</option>
                <option value="student">学生</option>
                <option value="counselor">辅导员</option>
                <option value="department">院系管理员</option>
                <option value="admin">超级管理员</option>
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
        <div class="card-header d-flex justify-content-between align-items-center">
          <strong>用户列表</strong>
          <button @click="showAddModal" class="btn btn-sm btn-primary">
            <i class="bi bi-plus-lg"></i> 新增用户
          </button>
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
                <th>用户名</th>
                <th>真实姓名</th>
                <th>角色</th>
                <th>所属组织</th>
                <th>邮箱</th>
                <th>创建时间</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in list" :key="item.id">
                <td>{{ item.id }}</td>
                <td>{{ item.username }}</td>
                <td>{{ item.real_name || '-' }}</td>
                <td>
                  <span :class="getRoleClass(item.role)">
                    {{ getRoleText(item.role) }}
                  </span>
                </td>
                <td>
                  <div v-if="item.organization_code">
                    <small>{{ item.organization_type === 'major' ? '专业：' : '学院：' }}{{ item.organization_code }}</small>
                  </div>
                  <span v-else class="text-muted">-</span>
                </td>
                <td>{{ item.email || '-' }}</td>
                <td>{{ formatDate(item.created_at) }}</td>
                <td>
                  <span :class="item.is_active ? 'badge bg-success' : 'badge bg-secondary'">
                    {{ item.is_active ? '正常' : '禁用' }}
                  </span>
                </td>
                <td>
                  <button @click="editUser(item)" class="btn btn-sm btn-outline-primary me-2">
                    编辑
                  </button>
                  <button @click="toggleStatus(item)" class="btn btn-sm btn-outline-warning me-2">
                    {{ item.is_active ? '禁用' : '启用' }}
                  </button>
                  <button @click="handleDeleteUser(item)" class="btn btn-sm btn-outline-danger"
                          :disabled="item.role === 'admin'">
                    删除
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

      <!-- 新增用户弹窗 -->
      <div v-if="addDialog" class="modal fade show d-block" tabindex="-1">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">新增用户</h5>
              <button @click="addDialog = false" type="button" class="btn-close"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">用户名/学号 <span class="text-danger">*</span></label>
                <input v-model="addForm.username" class="form-control" placeholder="请输入用户名或学号" />
              </div>
              <div class="mb-3">
                <label class="form-label">真实姓名 <span class="text-danger">*</span></label>
                <input v-model="addForm.real_name" class="form-control" placeholder="请输入真实姓名" />
              </div>
              <div class="mb-3">
                <label class="form-label">邮箱</label>
                <input v-model="addForm.email" class="form-control" placeholder="请输入邮箱" />
              </div>
              <div class="mb-3">
                <label class="form-label">角色 <span class="text-danger">*</span></label>
                <select v-model="addForm.role" class="form-select">
                  <option value="">请选择角色</option>
                  <option value="student">学生</option>
                  <option value="counselor">辅导员</option>
                  <option value="department">院系管理员</option>
                  <option value="teacher">就业办老师</option>
                  <option value="admin">超级管理员</option>
                </select>
              </div>
              <div v-if="['counselor', 'department'].includes(addForm.role)" class="mb-3">
                <label class="form-label">所属学院 <span class="text-danger">*</span></label>
                <input v-model="addForm.organization_code" class="form-control" placeholder="请输入学院名称（如：数学与计算机科学学院）" />
                <small class="text-muted">注：辅导员和院系管理员必须设置所属学院，用于权限隔离</small>
              </div>
              <div class="mb-3">
                <label class="form-label">密码 <span class="text-danger">*</span></label>
                <input v-model="addForm.password" type="password" class="form-control" placeholder="请输入密码" />
              </div>
            </div>
            <div class="modal-footer">
              <button @click="closeDialog" class="btn btn-secondary">取消</button>
              <button @click="handleSubmit" class="btn btn-primary" :disabled="submitting">
                {{ submitting ? '提交中...' : (editDialog ? '保存' : '创建') }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-if="addDialog" class="modal-backdrop fade show"></div>
    </div>
  </DefaultLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { getUserList, updateUserStatus, deleteUser, createUser } from '@/api/admin'
import request from '@/api/request'
import Pagination from '@/components/Pagination.vue'

const loading = ref(false)
const adding = ref(false)
const submitting = ref(false)
const addDialog = ref(false)
const editDialog = ref(false)
const editingUser = ref(null)
const list = ref([])

const filters = reactive({
  username: '',
  real_name: '',
  role: ''
})

const pagination = reactive({
  page: 1,
  size: 20,
  total: 0,
  pages: 0
})

const addForm = reactive({
  username: '',
  real_name: '',
  email: '',
  role: '',
  organization_code: '',
  password: ''
})

const editForm = reactive({
  id: null,
  username: '',
  real_name: '',
  email: '',
  role: '',
  organization_code: '',
  organization_type: ''
})

async function loadData() {
  loading.value = true
  try {
    const res = await getUserList({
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

function handlePageChange({ page, size }) {
  if (page) {
    pagination.page = page
  }
  if (size) {
    pagination.size = size
    pagination.page = 1
  }
  loadData()
}

function showAddModal() {
  addForm.username = ''
  addForm.real_name = ''
  addForm.email = ''
  addForm.role = ''
  addForm.organization_code = ''
  addForm.password = ''
  addDialog.value = true
}

async function handleAddUser() {
  if (!addForm.username || !addForm.real_name || !addForm.role || !addForm.password) {
    alert('请填写所有必填项')
    return
  }
  
  // 辅导员和院系管理员必须设置所属学院
  if (['counselor', 'department'].includes(addForm.role) && !addForm.organization_code) {
    alert('辅导员和院系管理员必须设置所属学院')
    return
  }

  adding.value = true
  try {
    const res = await createUser({
      username: addForm.username,
      real_name: addForm.real_name,
      email: addForm.email || null,
      role: addForm.role,
      organization_code: addForm.organization_code || null,
      organization_type: ['counselor', 'department'].includes(addForm.role) ? 'college' : undefined,
      password: addForm.password
    })
    if (res.success) {
      alert('用户创建成功')
      addDialog.value = false
      loadData()
    } else {
      alert(res.message || '创建失败')
    }
  } catch (e) {
    alert('创建失败：' + (e.message || '未知错误'))
  } finally {
    adding.value = false
  }
}

async function handleSubmit() {
  if (editDialog.value) {
    // 编辑用户
    if (!editForm.real_name || !editForm.role) {
      alert('请填写所有必填项')
      return
    }
    
    // 辅导员和院系管理员必须设置所属学院
    if (['counselor', 'department'].includes(editForm.role) && !editForm.organization_code) {
      alert('辅导员和院系管理员必须设置所属学院')
      return
    }
    
    submitting.value = true
    try {
      const res = await request.put(`/admin/users/${editForm.id}/role`, {
        role: editForm.role,
        organization_code: editForm.organization_code || null,
        organization_type: ['counselor', 'department'].includes(editForm.role) ? 'college' : editForm.organization_type
      })
      if (res.success) {
        alert('用户信息更新成功')
        closeDialog()
        loadData()
      } else {
        alert(res.message || '更新失败')
      }
    } catch (e) {
      alert('更新失败：' + (e.message || '未知错误'))
    } finally {
      submitting.value = false
    }
  } else {
    // 新增用户（调用 handleAddUser）
    await handleAddUser()
  }
}

function editUser(item) {
  editForm.id = item.id
  editForm.username = item.username
  editForm.real_name = item.real_name || ''
  editForm.email = item.email || ''
  editForm.role = item.role || ''
  editForm.organization_code = item.organization_code || ''
  editForm.organization_type = item.organization_type || ''
  editingUser.value = item
  editDialog.value = true
}

function closeDialog() {
  addDialog.value = false
  editDialog.value = false
  editingUser.value = null
}

async function toggleStatus(item) {
  if (!confirm(`确认${item.is_active ? '禁用' : '启用'}该用户？`)) return
  
  try {
    const res = await updateUserStatus(item.id, !item.is_active)
    if (res.success) {
      alert('操作成功')
      loadData()
    }
  } catch (e) {
    alert('操作失败')
  }
}

async function handleDeleteUser(item) {
  if (!confirm(`确认删除用户 ${item.username}？此操作不可恢复！`)) return
  
  try {
    const res = await deleteUser(item.id)
    if (res.success) {
      alert('删除成功')
      loadData()
    }
  } catch (e) {
    alert('删除失败')
  }
}

function getRoleText(role) {
  const map = {
    student: '学生',
    counselor: '辅导员',
    department: '院系管理员',
    admin: '超级管理员'
  }
  return map[role] || role
}

function getRoleClass(role) {
  const map = {
    student: 'badge bg-info',
    counselor: 'badge bg-primary',
    department: 'badge bg-warning',
    admin: 'badge bg-danger'
  }
  return map[role] || 'badge bg-secondary'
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

<style scoped>
/* Add your styles here if needed */
</style>
