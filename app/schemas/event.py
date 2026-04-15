# app/schemas/event.py - Esquemas de Pydantic para los eventos
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.schemas.event_status import EventStatusResponse
from app.schemas.event_repetition import EventRepetitionResponse
from app.schemas.event_types import EventTypeResponse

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
    task_list_id: int | None = None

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
    task_list_id: int | None = None

class EventResponse(BaseModel):
    id: int
    title: str
    description: str | None
    start_time: datetime  | None
    end_time: datetime | None
    type: EventTypeResponse | None
    public: bool
    show_in_tasks: bool
    color: str | None
    important: bool
    status: EventStatusResponse | None
    notification: bool
    repetition: EventRepetitionResponse | None
    task_list_id : int | None
    
    model_config = ConfigDict(
        from_attributes=True)