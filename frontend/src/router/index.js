import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/tareas',
      name: 'tareas',
      component: () => import('../views/Tareas.vue'),
    },
    {
      path: '/estadisticas',
      name: 'estadisticas',
      component: () => import('../views/Estadisticas.vue'),
    },
    {
      path: '/ajustes',
      name: 'ajustes',
      component: () => import('../views/Ajustes.vue'),
    },
    {
      path: '/asistente',
      name: 'asistente',
      component: () => import('../views/Asistente.vue'),
    },
  ],
})

export default router
