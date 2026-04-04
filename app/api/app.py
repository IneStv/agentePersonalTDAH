from fastapi import APIRouter, FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api import event, event_status, event_type
from app.core.database import get_db
from app.core.config import settings

app = FastAPI(title=settings.APP_NAME)
api_router = APIRouter(prefix=settings.API_PREFIX)

# Incluir routers
api_router.include_router(event.router)
api_router.include_router(event_status.router)
api_router.include_router(event_type.router)
# Abajo lo añadimos a la app principal

@api_router.get("/")
async def read_root():
    return {
        "msg": "Hello from FastAPI",
        "app": settings.APP_NAME,
        "database": settings.POSTGRES_DB
    }

@api_router.get("/health")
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

# Lo incluimos en la app principal
app.include_router(api_router)