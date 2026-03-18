
# Schemas Pydantic para validación
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EventCreate(BaseModel):
    title: str
    description: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    event_type: int | None = None
    public: bool = True
    show_in_tasks: bool = False
    color: str | None = "#ffffff"
    important: bool = False
    status: int | None = None
    notification: bool = False
    repetition: int | None = None

class EventResponse(BaseModel):
    id: int
    title: str
    description: str | None
    start_time: datetime | None
    end_time: datetime | None
    event_type: int | None
    public: bool
    show_in_tasks: bool
    color: str | None
    important: bool
    status: int | None
    notification: bool
    repetition: int | None
    
    model_config = ConfigDict(
        from_attributes=True)
    
def createEvent(EventCreate: EventCreate, db):
    """Crea un nuevo evento, los subtipos, estados y repeticiones deben existir previamente"""
    from app.models.event import Event
    db_event = Event(
        title=EventCreate.title,
        description=EventCreate.description,
        start_time=EventCreate.start_time,
        end_time=EventCreate.end_time,
        event_type=EventCreate.event_type,
        public=EventCreate.public,
        show_in_tasks=EventCreate.show_in_tasks,
        color=EventCreate.color,
        important=EventCreate.important,
        status=EventCreate.status,
        notification=EventCreate.notification,
        repetition=EventCreate.repetition
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return EventResponse.model_validate(db_event)