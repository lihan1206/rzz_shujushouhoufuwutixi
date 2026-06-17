import { createRouter, createWebHashHistory } from 'vue-router'
import { useUserStore } from '../store/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '控制台' },
      },
      {
        path: 'projects',
        name: 'Projects',
        component: () => import('../views/projects/ProjectList.vue'),
        meta: { title: '项目管理' },
      },
      {
        path: 'projects/:id',
        name: 'ProjectDetail',
        component: () => import('../views/projects/ProjectDetail.vue'),
        meta: { title: '项目详情' },
      },
      {
        path: 'audit',
        name: 'Audit',
        component: () => import('../views/Audit.vue'),
        meta: { title: '材料审核', admin: true },
      },
      {
        path: 'submissions',
        name: 'Submissions',
        component: () => import('../views/Submissions.vue'),
        meta: { title: '提交跟踪' },
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('../views/Statistics.vue'),
        meta: { title: '数据统计' },
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/settings/UserManage.vue'),
        meta: { title: '用户管理', admin: true },
      },
      {
        path: 'logs',
        name: 'Logs',
        component: () => import('../views/settings/OperationLogs.vue'),
        meta: { title: '操作日志', admin: true },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 数据售后服务体系系统` : '数据售后服务体系系统'

  if (to.meta.public) {
    return next()
  }

  const userStore = useUserStore()
  if (!userStore.user) {
    try {
      await userStore.fetchInfo()
    } catch (e) {
      return next('/login')
    }
  }

  if (to.meta.admin && userStore.user?.role !== 'admin') {
    return next('/dashboard')
  }

  next()
})

export default router
