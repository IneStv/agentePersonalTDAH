<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const email = ref('')
const password = ref('')

const errorLogin = ref('')
const serverError = ref('')

const loading = ref(false)
const API_URL = 'http://localhost:8000/api' // URL del backend

async function loginUser(){
  serverError.value = ''
  errorLogin.value = ''

  loading.value = true
  try{
    const response = await fetch(`${API_URL}/auth/login`,{
      method: 'POST',
      headers:{
        'Content-Type': 'application/json'
      },
      body:JSON.stringify({
        email: email.value,
        password: password.value,
      }),
    })

    const data = await response.json().catch(() =>({}))
    if(!response.ok){
      if(response.status === 401){
        errorLogin.value = 'Email o contraseña incorrectos'
      } else {
        serverError.value = data.message || 'Error del servidor. Por favor, inténtalo de nuevo más tarde.'
      }
    } else {
      // Guardar el token en localStorage
      localStorage.setItem('token', data.token)
      // Redirigir al usuario a la página principal
      router.push('/calendario')
    }
  }
  catch(err){
    serverError.value = 'Error del servidor. Por favor, inténtalo de nuevo más tarde.'
  }
  finally{
    loading.value = false
  }
}

</script>

#CONTENIDO-------------------------------------------------------------------------------

<template>
  <main class="login-page">
    <section class="login-form-section" aria-labelledby="login-title">
      <img alt="Logo" class="logo" src="../assets/logo_TFG.png" />

      <form class="login-form" @submit.prevent="loginUser" novalidate>
        <h1 id="login-title">Login</h1>

        <div class="form-group">
          <label for="email">Email</label> <!-- con v-model conectamos los campos -->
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
            autocomplete="current-password"
            required
          />
        </div>

        <p v-if="errorLogin" class="error-message" role="alert">{{ errorLogin }}</p>
        <p v-if="serverError" class="error-message" role="alert">{{ serverError }}</p>

        <button type="submit">Entrar</button>
      </form>
    </section>

    <aside class="register-section">
      <p>¿No tienes cuenta?</p>
      <router-link to="/registro" class="register-button">Regístrate</router-link>
    </aside>
  </main>
</template>

/* ESTILO-------------------------------------------------------------------------------

<style scoped>
.login-page {
  position: relative;
  display: grid; /*Dividimos la página en dos columnas */
  grid-template-columns: 70% 30%;
  min-height: 100vh;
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
  padding: 2.375rem 5% 2.375rem 4.7%;
}

.logo {
  width: 6.25rem;
  height: 6.25rem;
  object-fit: contain;
  border-radius: 0.75rem;
}

.login-form {
  width: min(18.125rem, 100%);
  margin-top: 3.125rem;
  margin-left: 15%;
}

.login-form h1 {
  margin-bottom: 1rem;
  color: var(--color-verde-oscuro);
  font-size: clamp(2.25rem, 6vw, var(--font-size-titulo));
  font-weight: var(--font-weight-titulos);
}

.form-group {
  display: flex;
  flex-direction: column;
  margin-bottom: 0.875rem;
}

.form-group label {
  margin-bottom: 0.25rem;
  color: var(--color-verde-oscuro);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-titulos);
}

.form-group input {
  width: 100%;
  height: 2.625rem;
  border: 0.0625rem solid var(--color-azul);
  border-radius: 0.625rem;
  padding: 0 0.875rem;
  color: var(--color-verde-oscuro);
  background: var(--color-blanco);
  outline: none;
  font-size: var(--font-size-base);
}

.form-group input:focus {
  border-color: var(--color-verde-principal);
  box-shadow: 0 0 0 0.1875rem rgba(113, 140, 120, 0.18);
}

.error-message {
  margin: 0.25rem 0;
  color: var(--color-rojo-oscuro);
  font-size: 0.8125rem;
}

.login-form button,
.register-button {
  border-radius: 999rem;
  color: var(--color-blanco);
  cursor: pointer;
  font-weight: var(--font-weight-titulos);
  text-transform: uppercase;
}

.login-form button {
  width: 100%;
  height: 2.625rem;
  margin-top: 0.125rem;
  border: 0;
  background: var(--color-verde-oscuro);
}

.register-section {
  display: flex;
  align-items: center;
  align-self: start;
  flex-direction: column;
  padding-top: clamp(8rem, 42vh, 20.3125rem);
  padding-right: clamp(0rem, 15vw, 12.5rem);
  color: var(--color-blanco);
  font-size: clamp(1.125rem, 2.5vw, var(--font-size-registro));
}

.register-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-top: 0.75rem;
  border: 0.125rem solid var(--color-blanco);
  padding: 0.625rem 1.625rem;
  background: transparent;
  text-decoration: none;
  font-size: var(--font-size-base);
}

.register-button:hover {
  background: var(--color-blanco);
  color: var(--color-verde-oscuro);
}

/* ESTILO RESPONSIVE---------------------------------------------------------------- */

@media (max-width: 47.5rem) {
  .login-page {
    display: flex;
    flex-direction: column;
  }

  .login-page::after {
    inset: auto 0 0;
    height: 13.125rem;
    clip-path: none;
  }

  .login-form-section {
    padding: 1.5rem 8%;
  }

  .login-form {
    width: min(22.5rem, 100%);
    margin: 5.5rem auto 0;
  }

  .register-section {
    position: absolute;
    right: 0;
    bottom: 3.7rem;
    left: 0;
    padding: 0;
  }

}
</style>
