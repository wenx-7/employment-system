/**
 * AI 智能分析 API
 */
import request from './request'

// 生成 AI 分析报告
export const generateReport = () => request.post('/ai/report')

// AI 对话
export const aiChat = (question) => request.post('/ai/chat', { question })
