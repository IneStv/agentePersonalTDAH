import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/Login.vue'
import RegistroView from '../views/Registro.vue'
import CalendarioView from '../views/Calendario.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // Redirigir la ruta raíz a /login
    { path: '/', 
      redirect: '/login' 
    },
    {
      path: '/login',
      component: LoginView,
    },
    {
      path: '/registro',
      name: 'registro',
      component: RegistroView,
    },
    {
      path: '/calendario',
      name: 'calendario',
      component: CalendarioView,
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
