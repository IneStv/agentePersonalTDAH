# app/services/metricsStatisticsService.py - Servicio para calcular estadísticas de métricas
from io import BytesIO

from matplotlib.figure import Figure
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func, select
from sqlalchemy.sql.operators import and_

from app.models import Metrics, MetricsValue, PossibleMetricValue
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
        .order_by(MetricsValue.metric_id, MetricsValue.value_id)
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
    request: MetricStatisticsSimpleResponse, db: Session
) -> BytesIO:
    """Genera una imagen a partir de las estadísticas simples de métricas."""
    fig = Figure(figsize=(10, 6))
    ax = fig.subplots()
    try:
        for metric_id, values in request.statistics.items():
            x = [value_id for value_id, count in values]
            y = [count for value_id, count in values]
            # Obtenemos el nombre de los valores para esa métrica
            value_names = (
                db.query(PossibleMetricValue.name, PossibleMetricValue.id)
                .filter(
                    and_(
                        PossibleMetricValue.metric_id == metric_id,
                        PossibleMetricValue.id.in_(x),
                    )
                )
                .all()
            )
            metric_name = db.query(Metrics.name).filter(Metrics.id == metric_id).first()
            if metric_name is not None:
                metric_name = metric_name[0]
            else:
                metric_name = f"Métrica {metric_id}"
            # Ordenamos los nombres de los valores en base a las value_id de X
            # # Diccionario {value_id: name}
            value_dict = {value_id: name for name, value_id in value_names}
            # Nombres ordenados según x
            ordered_names = [value_dict[value_id] for value_id in x]

            ax.bar(ordered_names, y, label=metric_name)

        ax.set_xlabel("Nombre del valor")
        ax.set_ylabel("Cantidad")
        ax.set_title(
            f"Métricas desde {request.start_date.strftime('%Y-%m-%d')} hasta {request.end_date.strftime('%Y-%m-%d')}"
        )
        ax.legend()
        # Guardamos la imagen en un buffer
        buf = BytesIO()
        fig.savefig(buf, format="png")
    except Exception as e:
        raise MetricsException(f"Error al generar la imagen: {str(e)}")
    finally:
        fig.clear()
    buf.seek(0)
    return buf
