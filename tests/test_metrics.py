# test/test_metrics.py
print("=== Tests Metrics ===")
from datetime import datetime
from sqlalchemy.orm import Session
from app.services.metricsService import createMetric, createPossibleMetricValue, createMetricValue, MetricsException
from app.schemas import MetricsCreate, PossibleMetricValueCreate, MetricsValueCreate
from app.models.event import FrequencyEnum, PresentationEnum, Metrics, PossibleMetricValue, MetricsValue

def create_metric(db : Session, name: str = "Test Metric") -> Metrics:
    """Crea una métrica de prueba en la base de datos"""
    metric = Metrics(
        name=name,
        frequency=FrequencyEnum.daily.value,
        presentation=PresentationEnum.abajo.value,
        ask=True
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric

def create_possible_metric_value(db: Session, metric_id: int, value: int = 1, name: str = "Possible Value 1") -> PossibleMetricValue:
    """Crea un valor posible de métrica de prueba en la base de datos"""
    possible_value = PossibleMetricValue(
        metric_id=metric_id,
        value=value,
        name=name
    )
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
        possible_values=None
    )
    response = createMetric(metric_data, db_session)

    metric = db_session.query(Metrics).filter_by(id=response.id).first()

    assert metric is not None
    assert metric.name == metric_data.name
    assert metric.frequency.value == metric_data.frequency
    assert metric.presentation != None
    assert metric.presentation.value == metric_data.presentation
    assert metric.ask == metric_data.ask

def test_create_possible_metric_value(db_session: Session):
    """Prueba la creación de un valor posible para una métrica"""
    metric = create_metric(db_session)
    possible_value_data = PossibleMetricValueCreate(
        metric_id=metric.id,
        value=1,
        name="Possible Value 1"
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
        timestamp= datetime.fromisoformat("2024-06-01T12:00:00Z"),
    )
    response = createMetricValue(metric_value_data, db_session)

    metric_value = db_session.query(MetricsValue).filter_by(id=response.id).first()
    
    assert metric_value is not None
    assert metric_value.metric_id == metric_value_data.metric_id
    assert metric_value.value_id == metric_value_data.value_id