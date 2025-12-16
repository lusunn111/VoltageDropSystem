import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '../layouts/MainLayout.vue'
import LoginView from '../views/LoginView.vue'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/',
      component: MainLayout,
      redirect: '/dashboard',
      meta: { requiresAuth: true },
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../views/DashboardView.vue')
        },
        {
          path: 'input',
          name: 'input',
          component: () => import('../layouts/InputLayout.vue'),
          redirect: '/input/device',
          children: [
            { path: 'device', name: 'input-device', component: () => import('../views/input/DeviceInput.vue') },
            { path: 'inspector', name: 'input-inspector', component: () => import('../views/input/InspectorInput.vue') },
            { path: 'standard', name: 'input-standard', component: () => import('../views/input/StandardInput.vue') },
            { path: 'experiment', name: 'input-experiment', component: () => import('../views/input/ExperimentInput.vue') },
            { path: 'result', name: 'input-result', component: () => import('../views/input/ResultInput.vue') }
          ]
        },
        {
          path: 'manage',
          name: 'manage',
          component: () => import('../layouts/ManageLayout.vue'),
          redirect: '/manage/device',
          children: [
            { path: 'device', name: 'manage-device', component: () => import('../views/manage/DeviceManage.vue') },
            { path: 'inspector', name: 'manage-inspector', component: () => import('../views/manage/InspectorManage.vue') },
            { path: 'standard', name: 'manage-standard', component: () => import('../views/manage/StandardManage.vue') },
            { path: 'experiment', name: 'manage-experiment', component: () => import('../views/manage/ExperimentManage.vue') },
            { path: 'result', name: 'manage-result', component: () => import('../views/manage/ResultManage.vue') }
          ]
        },
        {
          path: 'report',
          name: 'report',
          component: () => import('../views/ReportView.vue')
        }
      ]
    }
  ]
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!userStore.token) {
      next({ name: 'login' })
    } else {
      next()
    }
  } else {
    // Prevent logged-in users from visiting login page
    if (to.name === 'login' && userStore.token) {
      next({ name: 'dashboard' })
    } else {
      next()
    }
  }
})

export default router
