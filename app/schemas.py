from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.event import EffectEnum

# Event type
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

# Event status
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

# Event repetition
class EventRepetitionResponse(BaseModel):
    id: int
    name: str
    
    model_config = ConfigDict(
        from_attributes=True)

class ListEventRepetitionsResponse(BaseModel):
    repetitions: list[EventRepetitionResponse]
    skip: int
    limit: int
    

# Task list
class TaskListCreate(BaseModel):
    name: str
    position: int | None = None

class TaskListUpdate(BaseModel):
    name: str | None = None
    position: int | None = None

class TaskListResponse(BaseModel):
    id: int
    name: str
    position: int
    special: int | None = None
    
    model_config = ConfigDict(
        from_attributes=True)

class TaskListCompleteResponse(BaseModel):
    id: int
    name: str
    position: int
    special: int | None = None
    tasks: list[EventResponse] = []
    
    model_config = ConfigDict(
        from_attributes=True)
    
class ListTaskListsResponse(BaseModel):
    task_lists: list[TaskListResponse]
    skip: int
    limit: int

# Event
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
    start_time: datetime
    end_time: datetime | None
    type: EventTypeResponse | None
    public: bool
    show_in_tasks: bool
    color: str | None
    important: bool
    status: EventStatusResponse | None
    notification: bool
    repetition: EventRepetitionResponse | None
    task_list : TaskListResponse | None
    
    model_config = ConfigDict(
        from_attributes=True)