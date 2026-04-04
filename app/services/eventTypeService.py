from app.models import EventType
from pydantic import BaseModel, ConfigDict
from app.models.event import EffectEnum

class EventTypeCreate(BaseModel):
    name: str
    color: str | None = "#ffffff"
    effect: EffectEnum | None = EffectEnum.none

class EventTypeUpdate(BaseModel):
    name: str | None = None
    color: str | None = None
    effect: EffectEnum | None = None

class EventTypeResponse(BaseModel):
    id: int
    name: str
    color: str | None
    effect: EffectEnum | None
    
    model_config = ConfigDict(
        from_attributes=True)


class EventTypeException(Exception):
    """Excepción personalizada para errores relacionados con tipos de eventos"""
    pass

def createEventType(event_type: EventTypeCreate , db) -> EventTypeResponse:
    """Crea un nuevo tipo de evento en la base de datos"""
    new_event_type = EventType(
        name=event_type.name,
        color=event_type.color,
        effect=event_type.effect
    )
    db.add(new_event_type)
    db.commit()
    db.refresh(new_event_type)
    return EventTypeResponse.model_validate(new_event_type)

def getEventTypeById(event_type_id: int, db) -> EventTypeResponse | None:
    """Obtiene un tipo de evento por su ID"""
    event_type = db.query(EventType).filter(EventType.id == event_type_id).first()
    return EventTypeResponse.model_validate(event_type) if event_type else None

def getAllEventTypes(db) -> list[EventTypeResponse]:
    """Obtiene todos los tipos de eventos"""
    event_types = db.query(EventType).all()
    return [EventTypeResponse.model_validate(event_type) for event_type in event_types]

def updateEventType(event_type_id: int, event_type_update: EventTypeUpdate, db) -> EventTypeResponse | None:
    """Actualiza un tipo de evento existente"""
    db_event_type = db.query(EventType).filter(EventType.id == event_type_id).first()
    if not db_event_type:
        return None
    if event_type_update.name is not None:
        db_event_type.name = event_type_update.name
    if event_type_update.color is not None:
        db_event_type.color = event_type_update.color
    if event_type_update.effect is not None:
        db_event_type.effect = event_type_update.effect
    db.commit()
    db.refresh(db_event_type)
    return EventTypeResponse.model_validate(db_event_type)

def deleteEventType(event_type_id: int, db) -> bool:
    """Elimina un tipo de evento por su ID"""
    db_event_type = db.query(EventType).filter(EventType.id == event_type_id).first()
    if not db_event_type:
        return False
    db.delete(db_event_type)
    db.commit()
    return True
