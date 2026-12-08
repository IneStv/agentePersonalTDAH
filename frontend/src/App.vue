<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { CalendarDays, List, ChartNoAxesColumnIncreasing, Settings, MessageCircle,} from 'lucide-vue-next'

// Definición de los enlaces de navegación del menú lateral
const links = [
  { to: '/', label: 'Calendario', icon: CalendarDays },
  { to: '/tareas', label: 'Tareas', icon: List },
  { to: '/estadisticas', label: 'Estadísticas', icon: ChartNoAxesColumnIncreasing },
  { to: '/ajustes', label: 'Ajustes', icon: Settings },
]
</script>

#CONTENIDO-------------------------------------------------------------------------------

<template>
  <div class="app-layout">
    <header class="sidebar">
      <img alt="Logo" class="logo" src="./assets/logo_TFG.png" />

      <nav>
        <RouterLink
          v-for="item in links"
          :key="item.label"
          :to="item.to"
          class="nav-link"
        >
          <component :is="item.icon" class="nav-icon" aria-hidden="true" />
          <span>{{ item.label }}</span>
        </RouterLink>

        <RouterLink to="/asistente" class="nav-link assistant">
          <MessageCircle class="nav-icon" aria-hidden="true" />
          <span>Asistente</span>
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
  flex: 0 0 100px;
  flex-direction: column;
  align-items: center;
  height: 100%;
  min-height: 0;
  padding: 12px 8px;
  background: var(--color-verde-oscuro);
}

.logo {
  display: block;
  width: 94px;
  height: 94px;
  margin-bottom: 28px;
  object-fit: contain;
  border-radius: 12px;
}

nav {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.nav-link {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  width: 100%;
  padding: 0;
  border: 0;
  color: var(--color-blanco);
  font-size: 13px;
  text-decoration: none;
}

.nav-link:hover,
.nav-link.router-link-exact-active:hover {
  background-color: transparent;
}

.nav-icon {
  width: 45px;
  height: 45px;
  padding: 10px;
  border-radius: 14px;
  color: var(--color-blanco);
  background: var(--color-verde-principal);
}

.nav-link.router-link-exact-active .nav-icon {
  color: var(--color-verde-oscuro);
  background: var(--color-verde-claro);
}

.assistant {
  margin-top: 24px;
}

.page-content {
  flex: 1;
  height: 100%;
  min-width: 0;
  min-height: 0;
  padding: 24px;
  overflow-y: auto;
}

@media (min-width: 1024px) {
  .page-content {
    padding: 32px;
  }
}
</style>
