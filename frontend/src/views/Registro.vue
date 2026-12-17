<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter();

const username = ref('')
const email = ref('')
const password = ref('')

const emailError = ref('')
const passwordError = ref('')
const nameError = ref('')
const serverError = ref('')
const loading = ref(false)

const API_URL = 'http://localhost:8000/api' // URL del backend

function validateEmail() {
  const value = email.value.trim().toLowerCase()

  if (!value) {
    emailError.value = 'El email es obligatorio'
  } else if (value.length > 255) {
    emailError.value = 'El email no puede superar los 255 caracteres'
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    emailError.value = 'Introduce un email válido'
  } else {
    emailError.value = ''
  }
}

function validateUsername() {
  const value = username.value.trim()

  if (value.length > 50) {
    nameError.value = 'El nombre de usuario no puede superar los 50 caracteres'
  } else {
    nameError.value = ''
  }
}

function validatePassword() {
  const length = password.value.length

  if (length === 0) {
    passwordError.value = 'La contraseña es obligatoria'
  } else if (length < 8) {
    passwordError.value = 'La contraseña debe tener al menos 8 caracteres'
  } else if (length > 128) {
    passwordError.value = 'La contraseña no puede superar los 128 caracteres'
  } else {
    passwordError.value = ''
  }
}

async function registerUser(){
  serverError.value = ''

  validateEmail()
  validatePassword()
  validateUsername()

  if (emailError.value || passwordError.value || nameError.value) return

  loading.value = true
  try {
    const response = await fetch(`${API_URL}/auth/register`, {
      method:'POST',
      headers: {'Content-type': 'application/json'}, //Formato en el que se envían los datos al backend
      body: JSON.stringify({ //Convertimos los daots que hemos cogido a través de Java Script y los pasamos a a JSON
        username: username.value,
        email: email.value,
        password: password.value,
      }),
    })

    const data = await response.json().catch(() =>({})) //Si no se puede parsear la respuesta a JSON, devolvemos un objeto vacío

    if(!response.ok){
       throw new Error(typeof data.detail === 'string' ? data.detail : 'Error en la solicitud de registro')
    }
    router.push('/login') //Redirigimos al usuario a la página de login después de registrarse correctamente
  } catch (err) {
    serverError.value = err.message || 'Error en la solicitud de registro'
  }
  finally {
    loading.value = false
  }
}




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

      <form class="register-form" @submit.prevent="registerUser" novalidate> <!-- //Quitamos la validación del propio navegador para poder mostrar nuestros propios mensajes de error -->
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
            :class="{ invalid: nameError }"
            :aria-invalid="!!nameError"
            :aria-describedby="nameError ? 'username-error' : undefined"
          /> <!-- //Si hay error, asociamos el mensaje de error con aria-invalid al input y lo asociamos al input a través del aria-describedby -->
          <p v-if="nameError" id="username-error" class="error-message" role="alert">{{ nameError }}</p> <!-- //Si hay error, mostramos el mensaje de error y lo asociamos al input a través del aria-describedby -->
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
            :class="{ invalid: emailError }"
            :aria-invalid="!!emailError"
            :aria-describedby="emailError ? 'email-error' : undefined"
          />
          <p v-if="emailError" id="email-error" class="error-message" role="alert">{{ emailError }}</p>
        </div>

        <div class="form-group">
          <label for="password">Contraseña</label>
          <input
            id="password"
            v-model="password"
            type="password"
            autocomplete="new-password"
            required
            :class="{ invalid: passwordError }"
            :aria-invalid="!!passwordError"
            :aria-describedby="passwordError ? 'password-error' : undefined"
          />
          <p v-if="passwordError" id="password-error" class="error-message" role="alert">{{ passwordError }}</p>
        </div>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Registrando...' : 'Registrarse' }}
        </button>
        <p v-if="serverError" class="error-message" role="alert">{{ serverError }}</p>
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
  padding-top: clamp(8rem, 42vh, 20rem);
  padding-left: clamp(1.5rem, 3vw, 2.5rem);
  color: var(--color-blanco);
  font-size: var(--font-size-registro);
}

.login-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-top: 0.75rem;
  border: 0.125rem solid var(--color-blanco);
  border-radius: 999rem;
  padding: 0.625rem 1.625rem;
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
  padding: 2.5rem 12%;
}

.logo {
  display: block;
  width: 6.25rem;
  height: 6.25rem;
  margin-left: auto;
  object-fit: contain;
  border-radius: 0.75rem;
}

.register-form {
  width: min(19.6875rem, 100%);
  margin: 2.1875rem auto 0;
}

.register-form h1 {
  margin-bottom: 0.75rem;
  color: var(--color-verde-oscuro);
  font-size: var(--font-size-titulo);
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
  font-size: var(--font-size-base);
  outline: none;
}

.form-group input:focus {
  border-color: var(--color-verde-principal);
  box-shadow: 0 0 0 0.1875rem rgba(113, 140, 120, 0.18);
}

.register-form button {
  width: 100%;
  height: 2.625rem;
  margin-top: 0.125rem;
  border: 0;
  border-radius: 999rem;
  color: var(--color-blanco);
  background: var(--color-verde-oscuro);
  cursor: pointer;
  font-weight: var(--font-weight-titulos);
  text-transform: uppercase;
}

/* Borde rojo en el input */
.form-group input.invalid {
  border-color: var(--color-rojo-oscuro);
}

/* Mantiene el rojo aunque el input tenga el foco */
.form-group input.invalid:focus {
  border-color: var(--color-rojo-oscuro);
  box-shadow: 0 0 0 0.1875rem rgba(176, 0, 32, 0.15);
}

/* Texto del mensaje de error */
.error-message {
  margin: 0.25rem 0 0;
  color: var(--color-rojo-oscuro);
  font-size: 1rem;
}

.register-form button:disabled {
  cursor: wait;
  opacity: 0.7;
}

/*ESTILO RESPONSIVE ---------------------------------------------------------------------*/

@media (max-width: 47.5rem) {
  .register-page {
    display: flex;
    flex-direction: column;
  }

  .register-page::after {
    inset: auto 0 0;
    height: 11.25rem;
    clip-path: none;
  }

  .register-form-section {
    padding: 1.5rem 8%;
  }

  .register-form {
    width: min(22.5rem, 100%);
    margin: 3.5rem auto 0;
  }

  .register-form h1 {
    font-size: 2.25rem;
  }

  .login-section {
    position: absolute;
    right: 0;
    bottom: 2.9rem;
    left: 0;
    padding: 0;
    font-size: var(--font-size-base);
  }
}
</style>
