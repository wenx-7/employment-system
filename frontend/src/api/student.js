/**
 * 学生端 API
 */
import request from './request'

export const getMyInfo = () => request.get('/student/info')
export const saveInfo = (data) => request.post('/student/info', data)
export const submitReview = () => request.post('/student/submit')
export const getAuditLogs = () => request.get('/student/audit-logs')
