/**
 * 测试 axios 请求参数序列化
 */
import axios from 'axios'

const testApi = axios.create({
  baseURL: 'http://localhost:5000/api',
  timeout: 5000
})

// 测试 GET 请求参数
console.log('测试 1: GET 请求参数序列化')
const params = {
  username: '',
  real_name: '',
  role: '',
  page: 2,
  size: 10
}

// 模拟请求（不真正发送）
const config = {
  method: 'get',
  url: '/admin/users',
  params: params
}

console.log('请求参数对象:', params)
console.log('预期 URL: /admin/users?username=&real_name=&role=&page=2&size=10')

// 使用 axios.getUri 获取完整 URL
const fullUrl = testApi.getUri(config)
console.log('实际 URL:', fullUrl)

// 验证参数是否正确序列化
if (fullUrl.includes('page=2') && fullUrl.includes('size=10')) {
  console.log('✓ 参数序列化正常')
} else {
  console.log('✗ 参数序列化异常')
}

console.log('\n测试完成')
