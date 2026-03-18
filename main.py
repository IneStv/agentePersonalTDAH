from email.policy import default

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastmcp import FastMCP
from app.api.app import app as fastapi_app
from app.mcp.app import registerExtras
from fastmcp.server.providers.openapi import RouteMap, MCPType
from app.core.config import settings
from app.core.database import engine, Base
import app.models as models

# Cargar variables de entorno
load_dotenv()

# Crear las tablas en la base de datos (en producción, usa Alembic)
# Base.metadata.create_all(bind=engine)  # Descomenta para crear tablas automáticamente

# Generar servidor MCP desde la aplicación FastAPI
mcp = FastMCP.from_fastapi(
    app=fastapi_app,
    name="Personal Agent MCP",
    route_maps=[
        # GET with path params → ResourceTemplates
        RouteMap(
            methods=["GET"], 
            pattern=r".*\{.*\}.*", 
            mcp_type=MCPType.RESOURCE_TEMPLATE
        ),
        # Other GETs → Resources
        RouteMap(
            methods=["GET"], 
            pattern=r".*", 
            mcp_type=MCPType.RESOURCE
        ),
        # POST/PUT/DELETE → Tools (default)
    ],
)
registerExtras(mcp)  # Registrar herramientas adicionales en MCP

# Ruta para herramientas MCP 
mcp_app = mcp.http_app(path='/mcp')

#Crear una aplicación combinada que incluye ambas rutas
app = FastAPI(
    title="Personal Agent API with MCP",
    routes=[
        *mcp_app.routes,      # Rutas MCP
        *fastapi_app.routes,  # Rutas API originales
    ],
    lifespan=mcp_app.lifespan,
)

def init():
    """Función para inicializar la base de datos (crear tablas) y datos por defecto"""
    Base.metadata.create_all(bind=engine)
    # Insertar datos por defecto si no existen, (ya que se pueden modificar se deberia en el futuro una tabla de configuración)
    default_statuses = [
        {"name": "Pendiente", "position": 0},
        {"name": "En Proceso", "position": 1},
        {"name": "Realizado", "position": 2},
        {"name": "No realizado", "position": 3},
    ]
    default_types = [
        {"name": "Personal", "color": "#ff0000", "effect": "none"}
    ]
    default_repetitions = [
        {"name": "Diaria", "id": 0},
        {"name": "Diaria sin fin de semana", "id": 1},
        {"name": "Semanal", "id": 2},
        {"name": "Mensual", "id": 3},
        {"name": "Anual", "id": 4},
    ]
    # Cambiar a usar servicios para insertar datos por defecto
    from sqlalchemy.orm import Session
    db = Session(bind=engine)
    for status in default_statuses:
        if not db.query(models.EventStatus).filter_by(name=status["name"]).first():
            db.add(models.EventStatus(**status))
    for etype in default_types:
        if not db.query(models.EventType).filter_by(name=etype["name"]).first():
            db.add(models.EventType(**etype))
    for repetition in default_repetitions:
        if not db.query(models.Repetition).filter_by(name=repetition["name"]).first():
            db.add(models.Repetition(**repetition))
    db.commit()

if __name__ == "__main__":
    # - API Regular: http://localhost:8000/
    # - MCP para LLMs: http://localhost:8000/mcp/
    # - Documentación API: http://localhost:8000/docs
    print(f"🚀 Iniciando {settings.APP_NAME}")
    print(f"📊 Base de datos: {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}")
    print(f"Inicializando base de datos...")
    init()
    print(f"✅ Base de datos inicializada con tablas y datos por defecto")

    print(f"🌐 Servidor: http://{settings.APP_HOST}:{settings.APP_PORT}")
    print(f"📚 Documentación: http://{settings.APP_HOST}:{settings.APP_PORT}/docs")
    print(f"🔧 MCP disponible en: http://{settings.APP_HOST}:{settings.APP_PORT}/mcp")
    uvicorn.run(app, host=settings.APP_HOST, port=settings.APP_PORT)