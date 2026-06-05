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
    booleanMetric: bool

    model_config = ConfigDict(from_attributes=True)


class HabitRecordResponse(BaseModel):
    id: int
    habit_id: int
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
    booleanMetric: bool
    order: (
        int | None
    )  # Si no se proporciana se asignará automáticamente al final de la lista


class HabitUpdate(BaseModel):
    name: str | None
    description: str | None
    frequency: FrequencyEnum | None
    frequencyQuantity: int | None
    presentation: PresentationEnum | None
    emoji: str | None
    booleanMetric: bool | None


class HabitRecordCreate(BaseModel):
    habit_id: int
    date: datetime
    completion: int | bool


class HabitRecordUpdate(BaseModel):
    date: datetime | None
    completion: int | bool | None
