/**
 * ===================================================
 * 辅导员端 API 接口
 * ---------------------------------------------------
 * 功能：获取待审核列表、审核详情、提交审核意见、班级统计
 * ===================================================
 */
import request from './request'

/**
 * 获取待审核列表
 */
export const getCounselorReviewList = (params) =>
  request.get('/counselor/pending', { params })

/**
 * 获取审核详情
 */
export const getCounselorReviewDetail = (id) =>
  request.get(`/counselor/detail/${id}`)

/**
 * 提交审核意见
 */
export const auditEmployment = (employmentId, action, comment) =>
  request.post(`/counselor/review/${employmentId}`, {
    action,
    comment
  })

/**
 * 获取班级学生列表（用于班级统计）
 */
export const getStudentList = (params) =>
  request.get('/counselor/students', { params })
