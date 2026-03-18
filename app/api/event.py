"""
CRUD  de eventos
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.eventService import createEvent, EventCreate

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/", response_model=EventCreate, status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """Crea un nuevo evento, los subtipos, estados y repeticiones deben existir previamente"""
    db_event = createEvent(event, db) # Hay que gestionar la comprobación de que los subtipos, estados y repeticiones existen previamente
    return db_event