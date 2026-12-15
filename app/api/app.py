from fastapi import APIRouter, Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.auth import router as auth_router
from app.api.event import router as event_router
from app.api.event_status import router as event_status_router
from app.api.event_type import router as event_type_router
from app.api.habits import router as habits_router
from app.api.metrics import router as metrics_router
from app.api.repetition import router as repetition_router
from app.api.task_list import router as task_list_router
from app.core.config import settings
from app.core.cors import setup_cors
from app.core.database import get_db

app = FastAPI(title=settings.APP_NAME)
setup_cors(app)
api_router = APIRouter(prefix=settings.API_PREFIX)

# Incluir routers
api_router.include_router(auth_router)
api_router.include_router(event_router)
api_router.include_router(event_status_router)
api_router.include_router(event_type_router)
api_router.include_router(repetition_router)
api_router.include_router(task_list_router)
api_router.include_router(metrics_router)
api_router.include_router(habits_router)
# Abajo lo añadimos a la app principal


@api_router.get("/")
async def read_root():
    return {
        "msg": "Hello from FastAPI",
        "app": settings.APP_NAME,
        "database": settings.POSTGRES_DB,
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
            "db_name": settings.POSTGRES_DB,
        },
    }


# Lo incluimos en la app principal
app.include_router(api_router)
