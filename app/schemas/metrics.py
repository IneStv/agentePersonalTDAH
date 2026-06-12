# app/schemas/metrics.py - Esquemas de Pydantic para las métricas
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models import FrequencyEnum, PresentationEnum

# region Responses


class PossibleMetricValueResponse(BaseModel):
    id: int
    name: str
    emoji: str | None
    color: str | None
    value: int
    metric_id: int

    model_config = ConfigDict(from_attributes=True)


class MetricsValueResponse(BaseModel):
    id: int
    metric_id: int
    value_id: int
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class MetricsResponse(BaseModel):
    id: int
    name: str
    frequency: str
    presentation: str | None
    ask: bool

    model_config = ConfigDict(from_attributes=True)


class MetricsCompleteResponse(MetricsResponse):
    possible_values: list[PossibleMetricValueResponse]
    values: list[MetricsValueResponse]


# region Requests


class MetricsCreate(BaseModel):
    name: str
    frequency: FrequencyEnum
    presentation: PresentationEnum
    ask: bool = False
    possible_values: int | None = (
        None  # Crear automaticamente posibles valores de 0 a n
    )


class MetricsUpdate(BaseModel):
    name: str | None = None
    frequency: FrequencyEnum | None = None
    presentation: PresentationEnum | None = None
    ask: bool | None = None


class PossibleMetricValueCreate(BaseModel):
    metric_id: int
    value: int
    name: str
    emoji: str | None = None
    color: str | None = None


class PossibleMetricValueUpdate(BaseModel):
    value: int | None = None
    name: str | None = None
    emoji: str | None = None
    color: str | None = None


class MetricsValueCreate(BaseModel):
    metric_id: int
    value_id: int
    timestamp: datetime | None = (
        None  # Si no se proporciona, se usará la fecha y hora actual
    )


class MetricsValueUpdate(BaseModel):
    value_id: int | None = None
    timestamp: datetime | None = None
