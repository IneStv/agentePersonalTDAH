from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api import event
from app.core.database import get_db
from app.core.config import settings

# Importar routers de ejemplo (descomenta para usar)
# from app.api.tasks_example import router as tasks_router

app = FastAPI(title=settings.APP_NAME)

# Incluir routers (descomenta para activar el ejemplo de tareas)
app.include_router(event.router)

@app.get("/")
async def read_root():
    return {
        "msg": "Hello from FastAPI",
        "app": settings.APP_NAME,
        "database": settings.POSTGRES_DB
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Endpoint para verificar el estado de la aplicación y la base de datos"""
    try:
        # Intenta ejecutar una consulta simple para verificar la conexión
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "ok",
        "database": db_status,
        "config": {
            "app_name": settings.APP_NAME,
            "db_server": settings.POSTGRES_SERVER,
            "db_name": settings.POSTGRES_DB
        }
    }

