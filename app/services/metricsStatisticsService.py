# app/services/metricsStatisticsService.py - Servicio para calcular estadísticas de métricas
import io
from collections import defaultdict
from datetime import date, datetime, timedelta

import matplotlib.pyplot as plt
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func, select
from sqlalchemy.sql.operators import and_, or_

from app.models import FrequencyEnum, Metrics, MetricsValue, PossibleMetricValue
from app.schemas.metricsStatistics import (
    MetricStatisticsRequest,
    MetricStatisticsSimpleResponse,
)
from app.services.metricsService import MetricsException


def calculateSimpleMetricStatistics(
    request: MetricStatisticsRequest, db: Session
) -> MetricStatisticsSimpleResponse:
    """Obtiene para cada posible valro de las métricas solicitadas cuantas veces ha sido escogido en el rango de fechas indicado."""
    # Comprobar fecha
    if request.start_date > request.end_date:
        raise MetricsException(
            "La fecha de inicio no puede ser posterior a la fecha de fin"
        )
    query = (
        select(
            MetricsValue.metric_id,
            MetricsValue.value_id,
            func.count().label(
                "counted"
            ),  # Cuenta cuantas veces se ha repetido un valor en una metrica
        )
        .filter(
            and_(
                MetricsValue.metric_id.in_(request.metric_ids),
                and_(
                    MetricsValue.timestamp >= request.start_date,
                    MetricsValue.timestamp <= request.end_date,
                ),
            )
        )
        .group_by(MetricsValue.metric_id, MetricsValue.value_id)
        .order_by(MetricsValue.metric_id, MetricsValue.timestamp)
    )
    result = db.execute(query).fetchall()  # Ejecutamos la sentencia
    returned_result: dict[int, list[tuple[int, int]]] = {}
    for row in result:
        if row.metric_id not in returned_result:
            returned_result[row.metric_id] = []
        returned_result[row.metric_id].append((row.value_id, row.counted))
    result = None
    return MetricStatisticsSimpleResponse(
        start_date=request.start_date,
        end_date=request.end_date,
        statistics=returned_result,
    )


def generateImageFromSimpleMetricStatistics(
    request: MetricStatisticsSimpleResponse,
) -> bytes:
    """Genera una imagen a partir de las estadísticas simples de métricas."""
    fig, ax = plt.subplots()
    for metric_id, values in request.statistics.items():
        x = [value_id for value_id, count in values]
        y = [count for value_id, count in values]
        ax.bar(x, y, label=f"Métrica {metric_id}")
    ax.set_xlabel("ID del valor")
    ax.set_ylabel("Cantidad")
    ax.set_title(
        f"Estadísticas de métricas desde {request.start_date} hasta {request.end_date}"
    )
    ax.legend()
    # Guardamos la imagen en un buffer
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()
