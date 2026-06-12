# app/schemas/metricsStatistics.py - Esquemas para solicitudes y respuestas de estadísticas de métricas
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MetricStatisticsRequest(BaseModel):
    metric_ids: list[int]  # Lista de IDs de métricas a incluir en las estadísticas
    start_date: datetime  # Fecha de inicio del periodo
    end_date: datetime  # Fecha de fin del periodo
    group_by: str = "daily"  # Frecuencia de agrupación de las estadísticas (diaria, semanal, mensual..)


class MetricStatisticsSimpleResponse(BaseModel):
    start_date: datetime  # Fecha de inicio del periodo
    end_date: datetime  # Fecha de fin del periodo
    statistics: dict[
        int, list[tuple[int, int]]
    ]  # Key: id metrica, value lista de id valor posible, cantidad total
    model_config = ConfigDict(from_attributes=True)
