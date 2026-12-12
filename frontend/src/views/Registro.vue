<script setup>
import { ref } from 'vue'

const username = ref('')
const email = ref('')
const password = ref('')
</script>

#CONTENIDO-------------------------------------------------------------------------------

<template>
  <main class="register-page">
    <aside class="login-section">
      <p>¿Ya tienes cuenta?</p>
      <router-link to="/login" class="login-button">Login</router-link>
    </aside>

    <section class="register-form-section" aria-labelledby="register-title">
      <img alt="Logo" class="logo" src="../assets/logo_TFG.png" />

      <form class="register-form" @submit.prevent>
        <h1 id="register-title">Registro</h1>

        <div class="form-group">
          <label for="username">Usuario</label>
          <input
            id="username"
            v-model="username"
            type="text"
            placeholder="Tu nombre de usuario"
            autocomplete="username"
            required
          />
        </div>

        <div class="form-group">
          <label for="email">Email</label>
          <input
            id="email"
            v-model="email"
            type="email"
            placeholder="nombre@correo.com"
            autocomplete="email"
            required
          />
        </div>

        <div class="form-group">
          <label for="password">Contraseña</label>
          <input
            id="password"
            v-model="password"
            type="password"
            autocomplete="new-password"
            required
          />
        </div>

        <button type="submit">Registrarse</button>
      </form>
    </section>
  </main>
</template>

#ESTILO-------------------------------------------------------------------------------

<style scoped>
.register-page {
  position: relative;
  display: grid;
  grid-template-columns: 35% 65%;
  min-height: 100vh;
  overflow: hidden;
  background: var(--color-blanco-roto);
}

.register-page::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  background: var(--color-verde-principal);
  clip-path: polygon(0 0, 54% 0, 29% 100%, 0 100%);
  pointer-events: none;
}

.login-section,
.register-form-section {
  position: relative;
  z-index: 1;
}

.login-section {
  display: flex;
  align-items: center;
  flex-direction: column;
  padding-top: 390px;
  padding-left: 40px;
  color: var(--color-blanco);
  font-size: var(--font-size-registro);
}

.login-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-top: 12px;
  border: 2px solid var(--color-blanco);
  border-radius: 999px;
  padding: 10px 26px;
  color: var(--color-blanco);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-titulos);
  text-decoration: none;
  text-transform: uppercase;
}

.login-button:hover {
  background: var(--color-blanco);
  color: var(--color-verde-oscuro);
}

.register-form-section {
  min-width: 0;
  padding: 40px 12%;
}

.logo {
  display: block;
  width: 100px;
  height: 100px;
  margin-left: auto;
  object-fit: contain;
  border-radius: 12px;
}

.register-form {
  width: min(315px, 100%);
  margin: 90px auto 0;
}

.register-form h1 {
  margin-bottom: 12px;
  color: var(--color-verde-oscuro);
  font-size: var(--font-size-titulo);
  font-weight: var(--font-weight-titulos);
}

.form-group {
  display: flex;
  flex-direction: column;
  margin-bottom: 14px;
}

.form-group label {
  margin-bottom: 4px;
  color: var(--color-verde-oscuro);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-titulos);
}

.form-group input {
  width: 100%;
  height: 42px;
  border: 1px solid var(--color-azul);
  border-radius: 10px;
  padding: 0 14px;
  color: var(--color-verde-oscuro);
  background: var(--color-blanco);
  font-size: var(--font-size-base);
  outline: none;
}

.form-group input:focus {
  border-color: var(--color-verde-principal);
  box-shadow: 0 0 0 3px rgba(113, 140, 120, 0.18);
}

.register-form button {
  width: 100%;
  height: 42px;
  margin-top: 2px;
  border: 0;
  border-radius: 999px;
  color: var(--color-blanco);
  background: var(--color-verde-oscuro);
  cursor: pointer;
  font-weight: var(--font-weight-titulos);
  text-transform: uppercase;
}

@media (max-width: 760px) {
  .register-page {
    grid-template-columns: 1fr;
  }

  .register-page::after {
    inset: auto 0 0;
    height: 180px;
    clip-path: polygon(0 38%, 100% 0, 100% 100%, 0 100%);
  }

  .register-form-section {
    padding: 24px 8%;
  }

  .logo {
    width: 50px;
    height: 50px;
  }

  .register-form {
    width: min(360px, 100%);
    margin: 40px auto 0;
  }

  .register-form h1 {
    font-size: 36px;
  }

  .login-section {
    position: absolute;
    right: 0;
    bottom: 30px;
    left: 0;
    padding: 0;
    font-size: var(--font-size-base);
  }
}
</style>
