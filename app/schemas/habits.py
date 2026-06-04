# app/schemas/habits.py - Esquemas de Pydantic para los hábitos
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.event import FrequencyEnum, PresentationEnum

# region Responses


class HabitResponse(BaseModel):
    id: int
    name: str
    description: str | None
    frequency: FrequencyEnum
    frequencyQuantity: int
    presentation: PresentationEnum | None
    emoji: str | None
    order: int
    ask: bool
    booleanMetric: bool

    model_config = ConfigDict(from_attributes=True)


class HabitRecordResponse(BaseModel):
    id: int
    habitId: int
    date: datetime
    completion: int | bool

    model_config = ConfigDict(from_attributes=True)


class HabitCreate(BaseModel):
    name: str
    description: str | None
    frequency: FrequencyEnum
    frequencyQuantity: int
    presentation: PresentationEnum | None
    emoji: str | None
    ask: bool
    booleanMetric: bool


class HabitUpdate(BaseModel):
    name: str | None
    description: str | None
    frequency: FrequencyEnum | None
    frequencyQuantity: int | None
    presentation: PresentationEnum | None
    emoji: str | None
    ask: bool | None
    booleanMetric: bool | None


class HabitRecordCreate(BaseModel):
    habitId: int
    date: datetime
    completion: int | bool


class HabitRecordUpdate(BaseModel):
    date: datetime | None
    completion: int | bool | None
