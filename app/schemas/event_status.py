# app/schemas/event_status.py - Esquemas de Pydantic para los estados de eventos
from pydantic import BaseModel, ConfigDict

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