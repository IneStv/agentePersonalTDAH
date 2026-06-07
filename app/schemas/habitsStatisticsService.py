# app/schemas/habitsStatisticsService.py - Esquema para las estadísticas de hábitos
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.event import FrequencyEnum


class BasicHabitStatistics(BaseModel):
    date: datetime  # Fecha en la que se ha cumplido el hábito
    count: int | bool  # Cuanto ha cumplido el hábito


class HabitStatisticsSimpleResponse(
    BaseModel
):  # Unicamente incluye el número de veces que se ha cumplido el hábito en el periodo
    start_date: datetime  # Fecha de inicio del periodo
    end_date: datetime  # Fecha de fin del periodo
    statistics: dict[
        int, int
    ]  # Diccionario con key la id y value el número de veces que se ha cumplido el hábito en el periodo
    model_config = ConfigDict(from_attributes=True)


class HabitStatisticsResponse(BaseModel):
    start_date: datetime  # Fecha de inicio del periodo
    end_date: datetime  # Fecha de fin del periodo
    statistics: dict[
        int, list[BasicHabitStatistics]
    ]  # Diccionario con key la id y value una lista de fecha, número de veces que se ha cumplido el hábito en esa fecha
    model_config = ConfigDict(from_attributes=True)


class HabitStatisticsRequest(BaseModel):
    habit_ids: list[int]  # Lista de IDs de hábitos a incluir en las estadísticas
    start_date: datetime  # Fecha de inicio del periodo
    end_date: datetime  # Fecha de fin del periodo
    group_by: FrequencyEnum = (
        FrequencyEnum.daily
    )  # Frecuencia de agrupación de las estadísticas (diaria, semanal, mensual..)
