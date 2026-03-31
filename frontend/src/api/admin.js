/**
 * ===================================================
 * 管理员端 API 接口
 * ---------------------------------------------------
 * 功能：用户管理、操作日志、系统配置
 * ===================================================
 */
import request from './request'

/**
 * 获取用户列表
 */
export const getUserList = (params) =>
  request.get('/admin/users', { params })

/**
 * 创建用户
 */
export const createUser = (data) =>
  request.post('/admin/users', data)

/**
 * 修改用户角色
 */
export const changeRole = (userId, role) =>
  request.put(`/admin/users/${userId}/role`, { role })

/**
 * 启用/禁用用户
 */
export const updateUserStatus = (userId, isActive) =>
  request.put(`/admin/users/${userId}/toggle`, { is_active: isActive })

/**
 * 删除用户
 */
export const deleteUser = (userId) =>
  request.delete(`/admin/users/${userId}`)

/**
 * 获取操作日志列表
 */
export const getOperationLogs = (params) =>
  request.get('/admin/logs', { params })

/**
 * 获取系统配置
 */
export const getSystemConfig = () =>
  request.get('/admin/config')

/**
 * 更新系统配置
 */
export const updateSystemConfig = (data) =>
  request.put('/admin/config', data)

/**
 * 批量导入学生信息
 */
export const importStudents = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/admin/import/students', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 批量导入就业数据
 */
export const importEmployment = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/admin/import/employment', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 数据备份
 */
export const backupData = () =>
  request.get('/admin/backup', {
    responseType: 'blob'
  })

/**
 * 数据恢复
 */
export const restoreData = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/admin/restore', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 获取数据字典列表
 */
export const getDictionaries = (params) =>
  request.get('/admin/dictionaries', { params })

/**
 * 创建字典项
 */
export const createDictionary = (data) =>
  request.post('/admin/dictionaries', data)

/**
 * 更新字典项
 */
export const updateDictionary = (dictId, data) =>
  request.put(`/admin/dictionaries/${dictId}`, data)

/**
 * 删除字典项
 */
export const deleteDictionary = (dictId) =>
  request.delete(`/admin/dictionaries/${dictId}`)
