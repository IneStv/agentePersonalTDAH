# app/schemas/task_lists.py - Esquemas de Pydantic para las listas de tareas
from pydantic import BaseModel, ConfigDict
from app.schemas.event import EventResponse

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
    events: list[EventResponse] = []
    
    model_config = ConfigDict(
        from_attributes=True)
    
class ListTaskListsResponse(BaseModel):
    task_lists: list[TaskListResponse]
    skip: int
    limit: int