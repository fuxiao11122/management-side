import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: '景区AI数字人导览系统' }
  },
  {
    path: '/tourist',
    name: 'Tourist',
    component: () => import('@/views/TouristView.vue'),
    meta: { title: '智慧导览 · AI数字人' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.afterEach((to) => {
  document.title = to.meta.title || '景区AI数字人导览系统'
})

export default router
