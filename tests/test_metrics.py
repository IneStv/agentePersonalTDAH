# test/test_metrics.py
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.event import (
    FrequencyEnum,
    Metrics,
    MetricsValue,
    PossibleMetricValue,
    PresentationEnum,
)
from app.schemas import MetricsCreate, MetricsValueCreate, PossibleMetricValueCreate
from app.schemas.metrics import (
    MetricsUpdate,
    MetricsValueUpdate,
    PossibleMetricValueUpdate,
)
from app.services.metricsService import (
    createMetric,
    createMetricValue,
    createPossibleMetricValue,
    getMetric,
    updateMetric,
    updateMetricValue,
    updatePossibleMetricValue,
)

print("=== Tests Metrics ===")


def create_metric(db: Session, name: str = "Test Metric") -> Metrics:
    """Crea una métrica de prueba en la base de datos"""
    metric = Metrics(
        name=name,
        frequency=FrequencyEnum.daily.value,
        presentation=PresentationEnum.abajo.value,
        ask=True,
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


def create_possible_metric_value(
    db: Session, metric_id: int, value: int = 1, name: str = "Possible Value 1"
) -> PossibleMetricValue:
    """Crea un valor posible de métrica de prueba en la base de datos"""
    possible_value = PossibleMetricValue(metric_id=metric_id, value=value, name=name)
    db.add(possible_value)
    db.commit()
    db.refresh(possible_value)
    return possible_value


def test_create_metric(db_session: Session):
    """Prueba la creación de una métrica"""
    metric_data = MetricsCreate(
        name="Test Metric",
        frequency=FrequencyEnum.daily.value,
        presentation=PresentationEnum.abajo.value,
        ask=True,
        possible_values=None,
    )
    response = createMetric(metric_data, db_session)

    metric = db_session.query(Metrics).filter_by(id=response.id).first()

    assert metric is not None
    assert metric.name == metric_data.name
    assert metric.frequency.value == metric_data.frequency
    assert metric.presentation is not None
    assert metric.presentation.value == metric_data.presentation
    assert metric.ask == metric_data.ask


def test_create_possible_metric_value(db_session: Session):
    """Prueba la creación de un valor posible para una métrica"""
    metric = create_metric(db_session)
    possible_value_data = PossibleMetricValueCreate(
        metric_id=metric.id, value=1, name="Possible Value 1"
    )
    response = createPossibleMetricValue(possible_value_data, db_session)

    possible = db_session.query(PossibleMetricValue).filter_by(id=response.id).first()
    assert possible is not None
    assert possible.metric_id == possible_value_data.metric_id
    assert possible.value == possible_value_data.value
    assert possible.name == possible_value_data.name


def test_create_metric_value(db_session: Session):
    """Prueba la creación de un valor para una métrica"""
    metric = create_metric(db_session)
    possible = create_possible_metric_value(db_session, metric.id)
    metric_value_data = MetricsValueCreate(
        metric_id=metric.id,
        value_id=possible.id,
        timestamp=datetime.fromisoformat("2024-06-01T12:00:00Z"),
    )
    response = createMetricValue(metric_value_data, db_session)

    metric_value = db_session.query(MetricsValue).filter_by(id=response.id).first()

    assert metric_value is not None
    assert metric_value.metric_id == metric_value_data.metric_id
    assert metric_value.value_id == metric_value_data.value_id


def test_update_metric(db_session: Session):
    """Prueba la actualización de una métrica existente"""
    metric = create_metric(db_session)
    update_data = MetricsUpdate(
        name="Updated Metric",
        frequency=FrequencyEnum.weekly.value,
        presentation=PresentationEnum.arriba.value,
        ask=False,
    )
    updateMetric(metric.id, update_data, db_session)

    updated_metric = db_session.query(Metrics).filter_by(id=metric.id).first()

    assert updated_metric is not None
    assert updated_metric.name == update_data.name
    assert updated_metric.frequency.value == update_data.frequency
    assert updated_metric.presentation is not None
    assert updated_metric.presentation.value == update_data.presentation
    assert updated_metric.ask == update_data.ask


def to_utc_ts(dt):
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc).timestamp()
    return dt.astimezone(timezone.utc).timestamp()


def test_get_metric(db_session: Session):
    """Prueba la obtención de una métrica específica"""
    metric = create_metric(db_session)
    possible_value1 = create_possible_metric_value(
        db_session, metric.id, value=1, name="Value 1"
    )
    possible_value2 = create_possible_metric_value(
        db_session, metric.id, value=2, name="Value 2"
    )

    date1 = datetime.fromisoformat("2024-06-01T12:00:00Z")
    date2 = datetime.fromisoformat("2024-06-02T12:00:01Z")
    date3 = datetime.fromisoformat("2024-06-03T12:00:02Z")
    metric_value_data1 = MetricsValueCreate(
        metric_id=metric.id,
        value_id=possible_value1.id,
        timestamp=date1,
    )
    metric_value_data2 = MetricsValueCreate(
        metric_id=metric.id,
        value_id=possible_value2.id,
        timestamp=date2,
    )
    metric_value_data3 = MetricsValueCreate(
        metric_id=metric.id,
        value_id=possible_value2.id,
        timestamp=date3,
    )

    createMetricValue(metric_value_data1, db_session)
    createMetricValue(metric_value_data2, db_session)
    createMetricValue(metric_value_data3, db_session)

    response = getMetric(metric.id, db_session)
    assert response is not None
    assert response.id == metric.id
    list_possible_values = list(response.possible_values)

    assert (
        len(list_possible_values) == 2
    )  # Los valores estar ordenados por valor de menor a mayor
    assert list_possible_values[0].metric_id == metric.id
    assert list_possible_values[0].id == possible_value1.id
    assert list_possible_values[1].metric_id == metric.id
    assert list_possible_values[1].id == possible_value2.id

    list_values = list(
        response.values
    )  # Los valores deben estar ordenados por timestamp de más reciente a más antiguo
    assert (
        len(list_values) == 3
    )  # Usamos timestamp para que no tenga el cuenta la tz (no funciona tampoco)

    assert list_values[0].metric_id == metric.id
    assert list_values[0].value_id == possible_value2.id
    assert to_utc_ts(list_values[0].timestamp) == to_utc_ts(date3)
    assert list_values[1].metric_id == metric.id
    assert list_values[1].value_id == possible_value2.id
    assert to_utc_ts(list_values[1].timestamp) == to_utc_ts(date2)
    assert list_values[2].metric_id == metric.id
    assert list_values[2].value_id == possible_value1.id
    assert to_utc_ts(list_values[2].timestamp) == to_utc_ts(date1)


def test_update_possible_metric_value(db_session: Session):
    """Prueba la actualización de un valor posible de métrica"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(db_session, metric.id)

    update_data = PossibleMetricValueUpdate(value=10, name="Updated Possible Value")
    responseData = updatePossibleMetricValue(possible_value.id, update_data, db_session)
    assert responseData is not None  # Lo encuentra

    updated_possible_value = (
        db_session.query(PossibleMetricValue).filter_by(id=possible_value.id).first()
    )

    assert updated_possible_value is not None
    assert (
        updated_possible_value.metric_id == possible_value.metric_id
    )  # Debe mantenerlo si no se cambia
    assert updated_possible_value.value == update_data.value
    assert updated_possible_value.name == update_data.name


def test_update_metric_value(db_session: Session):
    """Prueba la actualización de un valor de métrica"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(db_session, metric.id)
    metric_value_data = MetricsValueCreate(
        metric_id=metric.id,
        value_id=possible_value.id,
        timestamp=datetime.fromisoformat("2024-06-01T12:00:00Z"),
    )
    metric_value = createMetricValue(metric_value_data, db_session)

    new_possible_value = create_possible_metric_value(
        db_session, metric.id, value=20, name="New Possible Value"
    )
    update_data = MetricsValueUpdate(
        value_id=new_possible_value.id,
        timestamp=datetime.fromisoformat("2024-06-02T12:00:00Z"),
    )
    responseData = updateMetricValue(metric_value.id, update_data, db_session)
    assert responseData is not None  # Lo encuentra

    updated_metric_value = (
        db_session.query(MetricsValue).filter_by(id=metric_value.id).first()
    )

    assert updated_metric_value is not None
    assert updated_metric_value.value_id == update_data.value_id
    assert to_utc_ts(updated_metric_value.timestamp) == to_utc_ts(update_data.timestamp)


# Tests pendientes:
# deleteMetric
# deletePossibleMetricValue
# deleteMetricValue
# listMetrics
# listPossibleMetricValues
# listMetricValues
# getPossibleMetricValue
# getMetricValue
