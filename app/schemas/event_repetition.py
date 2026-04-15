# app/schemas/event_repetition.py - Esquemas de Pydantic para las repeticiones de eventos
from pydantic import BaseModel, ConfigDict


class EventRepetitionResponse(BaseModel):
    id: int
    name: str
    
    model_config = ConfigDict(
        from_attributes=True)

class ListEventRepetitionsResponse(BaseModel):
    repetitions: list[EventRepetitionResponse]
    skip: int
    limit: int