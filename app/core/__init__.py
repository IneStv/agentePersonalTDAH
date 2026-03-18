"""
Core module - Configuración y utilidades centrales de la aplicación
"""

from app.core.config import settings
from app.core.database import Base, get_db, engine, SessionLocal

__all__ = ["settings", "Base", "get_db", "engine", "SessionLocal"]
