<script setup>
import { RouterLink, RouterView, useRoute } from 'vue-router'
import { CalendarDays, List, ChartNoAxesColumnIncreasing, Settings, MessageCircle, LogOut } from 'lucide-vue-next'

const route = useRoute()

// Definición de los enlaces de navegación del menú lateral
const links = [
  { id: 'calendario', to: '/calendario', label: 'Calendario', icon: CalendarDays },
  { id: 'tareas', to: '/tareas', label: 'Tareas', icon: List },
  { id: 'estadisticas', to: '/estadisticas', label: 'Estadísticas', icon: ChartNoAxesColumnIncreasing },
  { id: 'ajustes', to: '/ajustes', label: 'Ajustes', icon: Settings },
]
</script>

#CONTENIDO-------------------------------------------------------------------------------

<template>
  <RouterView v-if="route.path === '/login' || route.path === '/registro'" /> <!-- Si la ruta es /login, muestra el componente de login -->

  <div v-else class="app-layout"> <!-- De lo contrario, muestra el layout principal con el menu -->
    <header class="sidebar">
      <img alt="Logo" class="logo" src="./assets/logo_TFG.png" />

      <nav>
        <RouterLink
          v-for="item in links"
          :key="item.label"
          :id="`nav-${item.id}`"
          :to="item.to"
          class="nav-link"
        >
          <component :is="item.icon" class="nav-icon" aria-hidden="true" />
          <span>{{ item.label }}</span>
        </RouterLink>

        <RouterLink id="nav-asistente" to="/asistente" class="nav-link assistant">
          <MessageCircle class="nav-icon" aria-hidden="true" />
          <span>Asistente</span>
        </RouterLink>

        <RouterLink id="nav-logout" to="/" class="nav-link assistant">
          <LogOut class="nav-icon" aria-hidden="true" />
          <span>Salir</span>
        </RouterLink>
      </nav>
    </header>

    <main class="page-content">
      <RouterView />
    </main>
  </div>
</template>

#ESTILO-------------------------------------------------------------------------------

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
  min-height: 0;
  width: 100%;
  overflow: hidden;
}

.sidebar {
  display: flex;
  flex: 0 0 6.25rem;
  flex-direction: column;
  align-items: center;
  height: 100%;
  min-height: 0;
  padding: 0.75rem 0.5rem;
  background: var(--color-verde-oscuro);
}

.logo {
  display: block;
  width: 5.875rem;
  height: 5.875rem;
  object-fit: contain;
  border-radius: 0.75rem;
  margin-top: 0.3125rem;
}

nav {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.375rem;
  padding-top: 1.875rem;
}

.nav-link {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  width: 100%;
  padding: 0;
  border: 0;
  color: var(--color-blanco);
  font-size: 0.8125rem;
  text-decoration: none;
}

.nav-link:hover,
.nav-link.router-link-exact-active:hover {
  background-color: transparent;
}

.nav-icon {
  width: 2.8125rem;
  height: 2.8125rem;
  padding: 0.625rem;
  border-radius: 0.875rem;
  color: var(--color-blanco);
  background: var(--color-verde-principal);
}

#nav-calendario.router-link-exact-active .nav-icon {
  background: var(--color-verde-claro);
  color: var(--color-verde-oscuro);
}

#nav-tareas.router-link-exact-active .nav-icon {
  background: var(--color-amarillo);
  color: var(--color-verde-oscuro);
}

#nav-estadisticas.router-link-exact-active .nav-icon {
  background: var(--color-rojo-claro);
  color: var(--color-verde-oscuro);
}

#nav-ajustes.router-link-exact-active .nav-icon {
  background: var(--color-azul);
  color: var(--color-verde-oscuro);
}

#nav-asistente.router-link-exact-active .nav-icon {
  background: var(--color-verde-claro);
  color: var(--color-verde-oscuro);
}

.assistant {
  margin-top: 1.5625rem;
}

#nav-logout{
  margin-top: 0.3125rem;
}

.page-content {
  flex: 1;
  height: 100%;
  min-width: 0;
  min-height: 0;
  padding: 1.5rem;
  overflow-y: auto;
}

@media (min-width: 64rem) {
  .page-content {
    padding: 2rem;
  }
}
</style>
