
#CONTENIDO-------------------------------------------------------------------------------
<template>
    <div class="login">
        <div id="contenedor-login">
            <img alt="Logo" class="logo" src="../assets/logo_TFG.png" />
        </div>
        <h1>This is an Login page</h1>
    </div>
</template>

#ESTILO-------------------------------------------------------------------------------

<style> 
.login-page {
  background-color: var(--color-blanco-roto); 
}

#contenedor-login{
    display: block;
    width: 94px;
    height: 1000px;
    margin-bottom: 28px;
    object-fit: contain;
    border-radius: 12px;
    margin-top: 20px;
    Margin-left: 100px;
}

.logo {
    display: block;
    width: 94px;
    height: 94px;
    margin-bottom: 28px;
    object-fit: contain;
    border-radius: 12px;
    margin-top: 20px;
}

@media (min-width: 1024px) {
  .about {
    min-height: 100vh;
    display: flex;
    align-items: center;
  }
}
</style>
