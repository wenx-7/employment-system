/**
 * 可视化图表数据 API
 * 调用：Dashboard.vue 中各图表组件使用
 */
import request from './request'

// 获取所有图表数据（大屏一次性加载）
export const getAllCharts = () => request.get('/chart/all')

// 分别获取各维度数据
export const getOverview = () => request.get('/chart/overview')
export const getProvince = () => request.get('/chart/province')
export const getIndustry = () => request.get('/chart/industry')
export const getSalary = () => request.get('/chart/salary')
export const getCollegeStats = () => request.get('/chart/college')
export const getMatchRate = () => request.get('/chart/match-rate')
export const getTrend = () => request.get('/chart/trend')
