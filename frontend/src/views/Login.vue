<script setup>
import { ref } from 'vue'

// Guardamos lo que el usaurio escribe en los campos de email y contraseña
const username = ref('')
const password = ref('')
</script>

#CONTENIDO-------------------------------------------------------------------------------

<template>
  <main class="login-page">
    <section class="login-form-section" aria-labelledby="login-title">
      <img alt="Logo" class="logo" src="../assets/logo_TFG.png" />

      <form class="login-form" @submit.prevent>
        <h1 id="login-title">Login</h1>

        <div class="form-group">
          <label for="username">Email</label> <!-- con v-model conectamos los campos -->
          <input
            id="username"
            v-model="username" 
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
            autocomplete="current-password"
            required
          />
        </div>

        <button type="submit">Entrar</button>
      </form>
    </section>

    <aside class="register-section">
      <p>¿No tienes cuenta?</p>
      <router-link to="/registro" class="register-button">Regístrate</router-link>
    </aside>
  </main>
</template>

#ESTILO-------------------------------------------------------------------------------

<style scoped>
.login-page {
  position: relative;
  display: grid; /*Dividimos la página en dos columnas */
  grid-template-columns: 70% 30%;
  min-height: 100vh;
  overflow: hidden;
  background: var(--color-blanco-roto);
}

.login-page::after { /*Creamos la diagonal creando una capa adicional detrás del contenido */
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  background: var(--color-verde-principal);
  clip-path: polygon(47% 0, 100% 0, 100% 100%, 69% 100%); /*Creamos la diagonal con clip-path */
  pointer-events: none;
}

/*Ponemos los elementos sobre la seccion que hemos hecho en la anterior instrucción */
.login-form-section,
.register-section {
  position: relative;
  z-index: 1;
}

.login-form-section {
  min-width: 0;
  padding: 38px 5% 38px 4.7%;
}

.logo {
  width: 100px;
  height: 100px;
  object-fit: contain;
  border-radius: 12px;
}

.login-form {
  width: min(290px, 50%);
  margin-top: 120px;
  margin-left: 15%;
}

.login-form h1 {
  margin-bottom: 16px;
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
  outline: none;
  font-size: var(--font-size-base);
}

.form-group input:focus {
  border-color: var(--color-verde-principal);
  box-shadow: 0 0 0 3px rgba(113, 140, 120, 0.18);
}

.login-form button,
.register-button {
  border-radius: 999px;
  color: var(--color-blanco);
  cursor: pointer;
  font-weight: var(--font-weight-titulos);
  text-transform: uppercase;
}

.login-form button {
  width: 100%;
  height: 42px;
  margin-top: 2px;
  border: 0;
  background: var(--color-verde-oscuro);
}

.register-section {
  display: flex;
  align-items: center;
  align-self: start;
  flex-direction: column;
  padding-top: 400px;
  padding-right: 200px;
  color: var(--color-blanco);
  font-size: var(--font-size-registro);
}

.register-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-top: 12px;
  border: 2px solid var(--color-blanco);
  padding: 10px 26px;
  background: transparent;
  text-decoration: none;
  font-size: var(--font-size-base);
}

.register-button:hover {
  background: var(--color-blanco);
  color: var(--color-verde-oscuro);
}

@media (max-width: 760px) {
  .login-page {
    grid-template-columns: 1fr;
  }

  .login-page::after {
    inset: auto 0 0;
    height: 210px;
    clip-path: polygon(0 38%, 100% 0, 100% 100%, 0 100%);
  }

  .login-form-section {
    padding: 24px 8%;
  }

  .login-form {
    width: min(360px, 100%);
    margin: 70px auto 0;
  }

  .register-section {
    position: absolute;
    right: 0;
    bottom: 35px;
    left: 0;
    padding: 0;
  }
}
</style>
