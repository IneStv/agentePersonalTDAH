import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastmcp import FastMCP

import app.models as models
from app.api.app import app as fastapi_app
from app.core.config import settings
from app.core.database import Base, engine
from app.mcp.app import registerExtras
from app.services.eventRepetitionService import createAllRepetitions
from app.services.taskListService import createSpecialTaskLists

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

# Crear una aplicación combinada que incluye ambas rutas
app = FastAPI(
    title="Personal Agent API with MCP",
    routes=[
        *mcp_app.routes,  # Rutas MCP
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
        {"name": "Tarea", "color": "#ff00ff", "effect": "none", "id": 0},
        {"name": "Personal", "color": "#ff0000", "effect": "none", "id": 1},
        {"name": "Trabajo", "color": "#00ff00", "effect": "none", "id": 2},
        {"name": "Salud", "color": "#0000ff", "effect": "none", "id": 3},
        {"name": "Ocio", "color": "#ffff00", "effect": "none", "id": 4},
    ]
    # Cambiar a usar servicios para insertar datos por defecto
    from sqlalchemy.orm import Session

    db = Session(bind=engine)
    print(
        "Insertando estados por defecto..."
    )  # Se hace por id, y asi se pueden modificar
    for status in default_statuses:
        if (
            not db.query(models.EventStatus)
            .filter(models.EventStatus.position == status["position"])
            .first()
        ):
            db.add(models.EventStatus(**status))
    print("Insertando tipos por defecto...")
    for etype in default_types:
        if (
            not db.query(models.EventType)
            .filter(models.EventType.id == etype["id"])
            .first()
        ):
            db.add(models.EventType(**etype))
    db.commit()

    print("Insertando repeticiones por defecto...")
    if not createAllRepetitions(db):
        print("Error al crear repeticiones por defecto.")
    else:
        print("Repeticiones correctas.")
    try:
        createSpecialTaskLists(db)  # Crear listas de tareas especiales por defecto
        print("Listas de tareas especiales creadas correctamente.")
    except Exception as e:
        print(f"Error al crear listas de tareas especiales: {str(e)}")

    return


if __name__ == "__main__":
    # - API Regular: http://localhost:8000/api/
    # - MCP para LLMs: http://localhost:8000/mcp/
    # - Documentación API: http://localhost:8000/api/docs
    print(f"🚀 Iniciando {settings.APP_NAME}")
    print(
        f"📊 Base de datos: {settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )
    print("Inicializando base de datos...")
    init()
    print("✅ Base de datos inicializada con tablas y datos por defecto")
    # Si es settings.APP_HOST es 0.0.0.0 mostrar localhost
    if settings.APP_HOST == "0.0.0.0":
        display_host = "localhost"
    else:
        display_host = settings.APP_HOST
    print(f"🌐 API: http://{display_host}:{settings.APP_PORT}{settings.API_PREFIX}")
    print(f"📚 Documentación: http://{display_host}:{settings.APP_PORT}/docs")
    print(f"🔧 MCP disponible en: http://{display_host}:{settings.APP_PORT}/mcp")
    uvicorn.run(app, host=settings.APP_HOST, port=settings.APP_PORT)
