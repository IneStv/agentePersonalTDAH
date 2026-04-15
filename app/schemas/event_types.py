# app/schemas/event_types.py - Esquemas de Pydantic para los tipos de eventos
from app.models.event import EffectEnum
from pydantic import BaseModel, ConfigDict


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