# EventStatusService.py - Servicio para manejar estados de eventos en la aplicación
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.event import EventStatus
from pydantic import BaseModel, ConfigDict

# Schemas Pydantic para validación
class EventStatusCreate(BaseModel):
    name: str
    position: int | None = None

class EventStatusUpdate(BaseModel):
    name: str | None = None
    position: int | None = None

class EventStatusResponse(BaseModel):
    id: int
    name: str
    position: int | None = None
    
    model_config = ConfigDict(
        from_attributes=True)

def createEventStatus(EventStatusCreate: EventStatusCreate, db : Session) -> EventStatusResponse:
    """Crea un nuevo estado de evento"""
    # Asignar una posición siguiente (max position + 1) si no se proporciona
    max_status = db.query(EventStatus).order_by(EventStatus.position.desc()).first()
    next_position = (max_status.position + 1) if (max_status and max_status.position is not None) else 1

    db_event_status = EventStatus(
        name=EventStatusCreate.name,
        position=next_position,
    )
    db.add(db_event_status)
    db.commit()
    db.refresh(db_event_status)
    return EventStatusResponse.model_validate(db_event_status)

def getEventStatusById(event_status_id: int, db : Session) -> EventStatusResponse | None:
    """Obtiene un estado de evento por su ID"""
    db_event_status = db.query(EventStatus).filter(EventStatus.id == event_status_id).first()
    return EventStatusResponse.model_validate(db_event_status) if db_event_status else None

def getAllEventStatuses(db : Session) -> list[EventStatusResponse]:
    """Obtiene todos los estados de eventos"""
    return [EventStatusResponse.model_validate(status) for status in db.query(EventStatus).all()]

def updateEventStatus(event_status_id: int, EventStatusUpdate: EventStatusUpdate, db : Session) -> EventStatusResponse | None:
    """Actualiza un estado de evento existente"""
    db_event_status = db.query(EventStatus).filter(EventStatus.id == event_status_id).first()
    if not db_event_status:
        return None
    if EventStatusUpdate.name is not None:
        db_event_status.name = EventStatusUpdate.name
    if EventStatusUpdate.position is not None:
        db_event_status.position = EventStatusUpdate.position
    db.commit()
    db.refresh(db_event_status)
    return EventStatusResponse.model_validate(db_event_status)

def deleteEventStatus(event_status_id: int, db : Session) -> bool:
    """Elimina un estado de evento por su ID"""
    db_event_status = db.query(EventStatus).filter(EventStatus.id == event_status_id).first()
    if db_event_status is None:
        return False
    db.delete(db_event_status)
    db.commit()
    return True