"""
Ejemplo de configuración de CORS (Cross-Origin Resource Sharing)

Si necesitas que tu API sea accesible desde un frontend en otro dominio,
descomenta y configura CORS en tu app principal.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings


def setup_cors(app: FastAPI) -> None:
    """
    Configurar CORS para la aplicación FastAPI
    
    Uso en app/api/app.py:
        from app.core.cors import setup_cors
        
        app = FastAPI(title=settings.APP_NAME)
        setup_cors(app)
    """
    
    # Obtener los orígenes permitidos desde la configuración
    origins = settings.CORS_ORIGINS_LIST
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,  # Lista de orígenes permitidos
        allow_credentials=True,
        allow_methods=["*"],  # Permitir todos los métodos (GET, POST, etc.)
        allow_headers=["*"],  # Permitir todos los headers
    )
    
    print(f"🌐 CORS configurado para: {', '.join(origins)}")


# Ejemplo de configuración más restrictiva para producción
def setup_cors_strict(app: FastAPI) -> None:
    """
    Configuración CORS más restrictiva para producción
    """
    origins = settings.CORS_ORIGINS_LIST
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],  # Métodos específicos
        allow_headers=["Content-Type", "Authorization"],  # Headers específicos
        max_age=3600,  # Cache de preflight requests
    )
