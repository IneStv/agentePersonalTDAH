from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models import FrequencyEnum, Metrics, MetricsValue, PossibleMetricValue
from app.schemas import MetricStatisticsRequest
from app.services.habitsStatisticsService import generateImageFromSimpleStatistics
from app.services.metricsStatisticsService import (
    calculateSimpleMetricStatistics,
    generateImageFromSimpleMetricStatistics,
)

print("=== Tests Metrics statistics ===")


# Crear metricas y posibles valores
def create_metric_with_possible_values(
    db: Session, metric_id: int, possible_values: list[int]
):
    metric = Metrics(
        id=metric_id, name=f"Metric {metric_id}", frequency=FrequencyEnum.daily
    )
    db.add(metric)
    for value_id in possible_values:
        possible_value = PossibleMetricValue(
            id=value_id, metric_id=metric_id, value=value_id, name=f"Value {value_id}"
        )
        db.add(possible_value)
    db.commit()


# Añadir un valor
def add_value_to_metric(
    db: Session, metric_id: int, value_id: int, timestamp: datetime
):
    metric_value = MetricsValue(
        metric_id=metric_id, value_id=value_id, timestamp=timestamp
    )
    db.add(metric_value)
    db.commit()


date = datetime.fromisoformat("2024-06-01T12:00:00+00:00")


def test_calculate_simple_metric_statistics(db_session: Session):
    # Crear métricas y posibles valores
    create_metric_with_possible_values(db_session, 1, [1, 2, 3])
    create_metric_with_possible_values(db_session, 2, [4, 5])

    # Añadir valores a las métricas
    add_value_to_metric(db_session, 1, 1, date)
    add_value_to_metric(db_session, 1, 2, date + timedelta(days=1))
    add_value_to_metric(db_session, 1, 1, date + timedelta(days=2))
    add_value_to_metric(db_session, 2, 4, date)
    add_value_to_metric(db_session, 2, 5, date + timedelta(days=1))
    add_value_to_metric(db_session, 2, 5, date + timedelta(days=4))
    # Metrica1 - 1 hay 2, 2 hay 1
    # Metrica2 - 4 hay 1, 5 hay 1
    response = calculateSimpleMetricStatistics(
        request=MetricStatisticsRequest(
            metric_ids=[1, 2],
            start_date=date,
            end_date=date + timedelta(days=3),
        ),
        db=db_session,
    )
    assert response.statistics == {
        1: [(1, 2), (2, 1)],
        2: [(4, 1), (5, 1)],
    }

    image: bytes = generateImageFromSimpleMetricStatistics(response, db_session)
    assert image is not None
