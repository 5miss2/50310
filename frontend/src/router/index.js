import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layout/index.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '首页', requiresAuth: true }
      },
      {
        path: 'patients',
        name: 'Patients',
        component: () => import('@/views/patients/index.vue'),
        meta: { title: '患者管理', requiresAuth: true }
      },
      {
        path: 'patients/:id',
        name: 'PatientDetail',
        component: () => import('@/views/patients/detail.vue'),
        meta: { title: '患者详情', requiresAuth: true }
      },
      {
        path: 'exams',
        name: 'Exams',
        component: () => import('@/views/exams/index.vue'),
        meta: { title: '体检管理', requiresAuth: true }
      },
      {
        path: 'exams/records/:id',
        name: 'ExamRecordDetail',
        component: () => import('@/views/exams/record-detail.vue'),
        meta: { title: '体检记录详情', requiresAuth: true }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('@/views/reports/index.vue'),
        meta: { title: '报告管理', requiresAuth: true }
      },
      {
        path: 'reports/:id',
        name: 'ReportDetail',
        component: () => import('@/views/reports/detail.vue'),
        meta: { title: '报告详情', requiresAuth: true }
      },
      {
        path: 'compare/:patientId',
        name: 'CompareReports',
        component: () => import('@/views/reports/compare.vue'),
        meta: { title: '报告对比', requiresAuth: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  document.title = `${to.meta.title || '体检报告综合管理系统'}`
  
  if (to.meta.requiresAuth && !userStore.isAuthenticated) {
    next('/login')
  } else {
    next()
  }
})

export default router
