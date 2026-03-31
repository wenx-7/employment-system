/**
 * ===================================================
 * Vue Router 路由配置
 * ---------------------------------------------------
 * 作用：定义所有页面路由，配置权限守卫
 * 实现：根据用户角色控制可访问页面
 * ===================================================
 */
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: { requiresAuth: true, title: '数据大屏' }
  },
  //===== 学生端路由 =====
  {
    path: '/student/info',
    name: 'StudentInfo',
    component: () => import('@/views/student/InfoForm.vue'),
    meta: { requiresAuth: true, roles: ['student'], title: '就业信息录入' }
  },
  {
    path: '/student/status',
    name: 'StudentStatus',
    component: () => import('@/views/student/MyStatus.vue'),
    meta: { requiresAuth: true, roles: ['student'], title: '审核进度' }
  },
  // ===== 辅导员端路由 =====
  {
    path: '/counselor/review',
    name: 'CounselorReview',
    component: () => import('@/views/counselor/ReviewList.vue'),
    meta: { requiresAuth: true, roles: ['counselor'], title: '初审列表' }
  },
  {
    path: '/counselor/review/:id',
    name: 'CounselorReviewDetail',
    component: () => import('@/views/counselor/ReviewDetail.vue'),
    meta: { requiresAuth: true, roles: ['counselor'], title: '审核详情' }
  },
  {
    path: '/counselor/stats',
    name: 'CounselorStats',
    component: () => import('@/views/counselor/ClassStats.vue'),
    meta: { requiresAuth: true, roles: ['counselor'], title: '班级统计' }
  },
  // ===== 教师（就业办）端路由 =====
  {
    path: '/teacher/college-stats',
    name: 'TeacherCollegeStats',
    component: () => import('@/views/department/CollegeComparison.vue'),
    meta: { requiresAuth: true, roles: ['teacher'], title: '各学院对比' }
  },
  // ===== 院系管理员路由 =====
  {
    path: '/department/review',
    name: 'DeptReview',
    component: () => import('@/views/department/FinalReview.vue'),
    meta: { requiresAuth: true, roles: ['department'], title: '终审列表' }
  },
  {
    path: '/department/review/:id',
    name: 'DeptReviewDetail',
    component: () => import('@/views/department/ReviewDetail.vue'),
    meta: { requiresAuth: true, roles: ['department'], title: '审核详情' }
  },
  {
    path: '/department/stats',
    name: 'DeptStats',
    component: () => import('@/views/department/CollegeStats.vue'),
    meta: { requiresAuth: true, roles: ['department', 'admin'], title: '院系统计' }
  },
  {
    path: '/department/college-stats',
    name: 'DepartmentCollegeStats',
    component: () => import('@/views/department/CollegeComparison.vue'),
    meta: { requiresAuth: true, roles: ['department'], title: '各学院对比' }
  },
  // ===== 管理员路由 =====
  {
    path: '/admin/users',
    name: 'UserManage',
    component: () => import('@/views/admin/UserManage.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '用户管理' }
  },
  {
    path: '/admin/logs',
    name: 'OperationLog',
    component: () => import('@/views/admin/OperationLog.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '操作日志' }
  },
  {
    path: '/admin/config',
    name: 'SystemConfig',
    component: () => import('@/views/admin/SystemConfig.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '系统配置' }
  },
  {
    path: '/admin/import',
    name: 'DataImport',
    component: () => import('@/views/admin/DataImport.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'department'], title: '数据导入' }
  },
  {
    path: '/admin/backup',
    name: 'BackupRestore',
    component: () => import('@/views/admin/BackupRestore.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '备份恢复' }
  },
  {
    path: '/admin/system-monitor',
    name: 'SystemMonitor',
    component: () => import('@/views/admin/SystemMonitor.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '系统监控' }
  },
  // ===== AI 分析 =====
  {
    path: '/ai/assistant',
    name: 'AIAssistant',
    component: () => import('@/views/ai/AIAssistant.vue'),
    meta: { requiresAuth: true, title: 'AI 智能分析' }
  },
  // ===== 账号管理 =====
  {
    path: '/account',
    name: 'Account',
    component: () => import('@/views/Account.vue'),
    meta: { requiresAuth: true, title: '账号管理' }
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

//===== 全局路由守卫：未登录跳转登录页，角色不符提示无权限 =====
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()

  if (to.meta.requiresAuth !== false && !userStore.isLoggedIn) {
    return next('/login')
  }

  // 只有当路由配置了 roles 时才检查角色权限
  if (to.meta.roles && Array.isArray(to.meta.roles) && !to.meta.roles.includes(userStore.userRole)) {
    alert('权限不足，无法访问此页面')
    return next(from.path || '/dashboard')
  }

  next()
})

export default router
