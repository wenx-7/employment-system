/**
 * 认证相关 API
 */
import request from './request'

// 登录
export const login = (data) => request.post('/auth/login', data)

// 注册
export const register = (data) => request.post('/auth/register', data)

// 获取当前用户信息
export const getProfile = () => request.get('/auth/info')

// 登出
export const logout = () => request.post('/auth/logout')
