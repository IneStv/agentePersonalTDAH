from dotenv import load_dotenv
from fastapi import FastAPI
from fastmcp import FastMCP

import app.models as models
from app.api.app import app as fastapi_app
from app.core.config import settings
from app.core.cors import setup_cors
from app.core.database import Base, engine
from app.initial import initialize_database
from app.mcp.app import registerExtras

# Cargar variables de entorno
load_dotenv()

# Generar servidor MCP desde la aplicación FastAPI
mcp = FastMCP.from_fastapi(
    app=fastapi_app,
    name="Personal Agent MCP",
)
registerExtras(mcp)  # Registrar herramientas adicionales en MCP

# Ruta para herramientas MCP
mcp_app = mcp.http_app(path="/mcp", transport="streamable-http")

# Main
# - API Regular: http://localhost:8000/api/
# - MCP para LLMs: http://localhost:8000/mcp/
# - Documentación API: http://localhost:8000/api/docs
print(f"🚀 Iniciando {settings.APP_NAME}")
print(
    f"📊 Base de datos: {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
)
print("Inicializando base de datos...")
initialize_database(Base, engine)
print("✅ Base de datos inicializada con tablas y datos por defecto")
# Si es settings.APP_HOST es 0.0.0.0 mostrar localhost
if settings.APP_HOST == "0.0.0.0":
    display_host = "localhost"
else:
    display_host = settings.APP_HOST
print(f"🌐 API: http://{display_host}:{settings.APP_PORT}{settings.API_PREFIX}")
print(f"📚 Documentación: http://{display_host}:{settings.APP_PORT}/docs")
print(f"🔧 MCP disponible en: http://{display_host}:{settings.APP_PORT}/mcp")


# Crear una aplicación combinada que incluye ambas rutas
true_app = FastAPI(
    title="Personal Agent API with MCP",
    routes=[
        *mcp_app.routes,  # Rutas MCP
        *fastapi_app.routes,  # Rutas API originales
    ],
    lifespan=mcp_app.lifespan,
)
setup_cors(true_app)
