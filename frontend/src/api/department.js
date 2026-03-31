/**
 * ===================================================
 * 院系管理员端 API 接口
 * ---------------------------------------------------
 * 功能：获取终审列表、审核详情、提交审核意见、院系统计
 * ===================================================
 */
import request from './request'

/**
 * 获取待终审列表
 */
export const getDeptReviewList = (params) =>
  request.get('/department/pending', { params })

/**
 * 获取审核详情
 */
export const getDeptReviewDetail = (id) =>
  request.get(`/department/detail/${id}`)

/**
 * 提交终审意见
 */
export const finalAudit = (employmentId, action, comment) =>
  request.post(`/department/review/${employmentId}`, {
    action,
    comment
  })

/**
 * 获取院系统计数据
 */
export const getCollegeStats = (params) =>
  request.get('/department/stats', { params })
