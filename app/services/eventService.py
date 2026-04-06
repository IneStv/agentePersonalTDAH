# EventService.py - Servicio para manejar eventos en la aplicación
from datetime import datetime
from app.models.event import Event
from pydantic import BaseModel, ConfigDict
from typing import Any
from app.services.eventRepetitionService import EventRepetitionResponse, calculateExtraRepetition
from app.services.eventStatusService import EventStatusResponse
from app.services.eventTypeService import EventTypeResponse

# Schemas Pydantic para validación
class EventCreate(BaseModel):
    title: str
    description: str | None = None
    start_time: datetime
    end_time: datetime | None = None
    type_id: int | None = None
    public: bool = True
    show_in_tasks: bool = False
    color: str | None = "#ffffff"
    important: bool = False
    status_id: int | None = None
    notification: bool = False
    repetition_id: int | None = None

class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    type_id: int | None = None
    public: bool | None = None
    show_in_tasks: bool | None = None
    color: str | None = None
    important: bool | None = None
    status_id: int | None = None
    notification: bool | None = None
    repetition_id: int | None = None

class EventResponse(BaseModel):
    id: int
    title: str
    description: str | None
    start_time: datetime
    end_time: datetime | None
    type: EventTypeResponse | None
    public: bool
    show_in_tasks: bool
    color: str | None
    important: bool
    status: EventStatusResponse | None
    notification: bool
    repetition_id: EventRepetitionResponse | None
    
    model_config = ConfigDict(
        from_attributes=True)

class EventException(Exception):
    """Excepción personalizada para errores relacionados con eventos"""
    pass

def validateEvent(event: EventCreate | EventUpdate):
    """Valida los datos de un evento antes de crear o actualizar"""
    if not event.start_time or not event.end_time:# Habria que obtener el original y comprar
        return
    
    if event.end_time and event.end_time < event.start_time:
        raise EventException("La fecha de finalización no puede ser anterior a la fecha de inicio.")
    
def createEvent(EventCreate: EventCreate, db) -> EventResponse:
    """Crea un nuevo evento, los subtipos, estados y repeticiones deben existir previamente"""
    validateEvent(EventCreate)
    extra_repetition = calculateExtraRepetition(EventCreate.start_time, EventCreate.repetition_id)
    
    db_event = Event(
        title=EventCreate.title,
        description=EventCreate.description,
        start_time=EventCreate.start_time,
        end_time=EventCreate.end_time,
        type_id=EventCreate.type_id,
        public=EventCreate.public,
        show_in_tasks=EventCreate.show_in_tasks,
        color=EventCreate.color,
        important=EventCreate.important,
        status_id=EventCreate.status_id,
        notification=EventCreate.notification,
        repetition_id=EventCreate.repetition_id,
        extraRepeticion=extra_repetition
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return EventResponse.model_validate(db_event)

def getEvent(event_id: int, db) -> EventResponse | None:
    """Obtiene un evento por su ID"""
    db_event = db.query(Event).filter(Event.id == event_id, Event.start_time != None).first()
    if db_event is None:
        return None
    return EventResponse.model_validate(db_event)

def updateEvent(event_id: int, event_data: EventUpdate, db) -> EventResponse | None:
    """Actualiza un evento por su ID"""
    validateEvent(event_data)
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        return None
    for key, value in event_data.model_dump(exclude_unset=True).items():
        setattr(db_event, key, value)
    
    #Recalcular la información adicional de la repetición si se ha modificado la fecha de inicio o la repetición
    if event_data.start_time or event_data.repetition_id:
        start_time = event_data.start_time if event_data.start_time else db_event.start_time
        repetition_id = event_data.repetition_id if event_data.repetition_id else db_event.repetition_id
        db_event.extraRepeticion = calculateExtraRepetition(start_time, repetition_id)

    db.commit()
    db.refresh(db_event)
    return EventResponse.model_validate(db_event)

def deleteEvent(event_id: int, db) -> bool:
    """Elimina un evento por su ID"""
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        return False
    db.delete(db_event)
    db.commit()
    return True

def listEvents(skip: int, limit: int, db) -> list[EventResponse]:
    """Lista todos los eventos dentro del rango"""
    if skip < 0 or limit <= 0:
        raise EventException("Los parámetros de paginación no son válidos.")
    db_events = db.query(Event).filter(Event.start_time != None).order_by(Event.id).offset(skip).limit(limit).all()
    return [EventResponse.model_validate(event) for event in db_events]