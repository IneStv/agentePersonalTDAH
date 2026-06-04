# app/services/metricsService.py - Servicios para la gestión de métricas
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models import Metrics, MetricsValue, PossibleMetricValue
from app.models.event import FrequencyEnum, PresentationEnum
from app.schemas import (
    MetricsCreate,
    MetricsResponse,
    MetricsUpdate,
    MetricsValueCreate,
    MetricsValueResponse,
    PossibleMetricValueCreate,
    PossibleMetricValueResponse,
    PossibleMetricValueUpdate,
)
from app.schemas.metrics import MetricsCompleteResponse, MetricsValueUpdate


class MetricsException(Exception):
    """Excepción personalizada para errores relacionados con las métricas"""

    pass


# region Create


def createMetric(metric: MetricsCreate, db: Session) -> MetricsResponse:
    """Crea una nueva métrica en la base de datos"""

    if metric.frequency not in FrequencyEnum.__members__:
        raise MetricsException(f"Frecuencia no válida: {metric.frequency}")
    if metric.presentation not in PresentationEnum.__members__:
        raise MetricsException(f"Presentación no válida: {metric.presentation}")

    new_metric = Metrics(
        name=metric.name,
        frequency=metric.frequency,
        presentation=metric.presentation,
        ask=metric.ask,
    )
    db.add(new_metric)
    if metric.possible_values:
        # Bucle para agregar los posibles valores de la métrica de 0 a possible_values
        for value in range(metric.possible_values):
            new_value = PossibleMetricValue(
                value=value, name=str(value), metric_id=new_metric.id
            )
            db.add(new_value)
    db.commit()
    db.refresh(new_metric)
    return MetricsResponse.model_validate(new_metric)


def createPossibleMetricValue(
    value: PossibleMetricValueCreate, db: Session
) -> PossibleMetricValueResponse:
    """Crea un nuevo valor posible para una métrica específica"""
    new_value = PossibleMetricValue(
        value=value.value,
        name=value.name,
        emoji=value.emoji,
        color=value.color,
        metric_id=value.metric_id,
    )
    db.add(new_value)
    db.commit()
    db.refresh(new_value)
    return PossibleMetricValueResponse.model_validate(new_value)


def createMetricValue(
    metric_value: MetricsValueCreate, db: Session
) -> MetricsValueResponse:
    """Crea un nuevo valor para una métrica específica"""
    if metric_value.timestamp is None:
        metric_value.timestamp = datetime.now(timezone.utc)
    new_metric_value = MetricsValue(
        metric_id=metric_value.metric_id,
        value_id=metric_value.value_id,
        timestamp=metric_value.timestamp,
    )
    db.add(new_metric_value)
    db.commit()
    db.refresh(new_metric_value)
    return MetricsValueResponse.model_validate(new_metric_value)


# region Update


def updateMetric(
    metric_id: int, metric: MetricsUpdate, db: Session
) -> MetricsResponse | None:
    """Actualiza una métrica existente en la base de datos"""
    existing_metric = db.query(Metrics).filter(Metrics.id == metric_id).first()
    if not existing_metric:
        return None

    if metric.name is not None:
        existing_metric.name = metric.name

    if metric.frequency is not None:
        frequency = FrequencyEnum[metric.frequency]
        if frequency is not None:
            existing_metric.frequency = frequency
        else:
            raise MetricsException(f"Frecuencia no válida: {metric.frequency}")

    if metric.presentation is not None:
        presentation = PresentationEnum[metric.presentation]
        if presentation is not None:
            existing_metric.presentation = presentation
        else:
            raise MetricsException(f"Presentación no válida: {metric.presentation}")

    if metric.ask is not None:
        existing_metric.ask = metric.ask
    db.commit()
    db.refresh(existing_metric)
    return MetricsResponse.model_validate(existing_metric)


def updatePossibleMetricValue(
    value_id: int, value: PossibleMetricValueUpdate, db: Session
) -> PossibleMetricValueResponse | None:
    """Actualiza un valor posible existente para una métrica específica"""
    existing_value = (
        db.query(PossibleMetricValue).filter(PossibleMetricValue.id == value_id).first()
    )
    if not existing_value:
        return None

    if value.value is not None:
        existing_value.value = value.value
    if value.name is not None:
        existing_value.name = value.name
    if value.emoji is not None:
        existing_value.emoji = value.emoji
    if value.color is not None:
        existing_value.color = value.color

    db.commit()
    db.refresh(existing_value)
    return PossibleMetricValueResponse.model_validate(existing_value)


def updateMetricValue(
    metric_value_id: int, metric_value: MetricsValueUpdate, db: Session
) -> MetricsValueResponse | None:
    """Actualiza un valor existente para una métrica específica"""
    existing_metric_value = (
        db.query(MetricsValue).filter(MetricsValue.id == metric_value_id).first()
    )
    if not existing_metric_value:
        return None

    if metric_value.value_id is not None:
        existing_metric_value.value_id = metric_value.value_id
    if metric_value.timestamp is not None:
        existing_metric_value.timestamp = metric_value.timestamp

    db.commit()
    db.refresh(existing_metric_value)
    return MetricsValueResponse.model_validate(existing_metric_value)


# region Delete


def deleteMetric(metric_id: int, db: Session) -> bool:
    """Elimina una métrica de la base de datos"""
    existing_metric = db.query(Metrics).filter(Metrics.id == metric_id).first()
    if not existing_metric:
        return False
    try:
        db.delete(existing_metric)
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False


def deletePossibleMetricValue(value_id: int, db: Session) -> bool:
    """Elimina un valor posible de una métrica específica"""
    existing_value = (
        db.query(PossibleMetricValue).filter(PossibleMetricValue.id == value_id).first()
    )
    if not existing_value:
        return False
    try:
        db.delete(existing_value)
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False


def deleteMetricValue(metric_value_id: int, db: Session) -> bool:
    """Elimina un valor de una métrica específica"""
    existing_metric_value = (
        db.query(MetricsValue).filter(MetricsValue.id == metric_value_id).first()
    )
    if not existing_metric_value:
        return False
    try:
        db.delete(existing_metric_value)
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False


# region List


def listMetrics(skip: int, limit: int, db: Session) -> list[MetricsResponse]:
    """Lista todas las métricas disponibles en la base de datos"""
    metrics = db.query(Metrics).order_by(Metrics.id).offset(skip).limit(limit).all()
    return [MetricsResponse.model_validate(metric) for metric in metrics]


def listPossibleMetricValues(
    metric_id: int, skip: int, limit: int, db: Session
) -> list[PossibleMetricValueResponse]:
    """Lista todos los valores posibles para una métrica específica"""
    values = (
        db.query(PossibleMetricValue)
        .filter(PossibleMetricValue.metric_id == metric_id)
        .order_by(PossibleMetricValue.value.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [PossibleMetricValueResponse.model_validate(value) for value in values]


def listMetricValues(
    metric_id: int, skip: int, limit: int, db: Session
) -> list[MetricsValueResponse]:
    """Lista todos los valores registrados para una métrica específica"""
    metric_values = (
        db.query(MetricsValue)
        .filter(MetricsValue.metric_id == metric_id)
        .order_by(MetricsValue.timestamp.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        MetricsValueResponse.model_validate(metric_value)
        for metric_value in metric_values
    ]


# region Get


def getMetric(metric_id: int, db: Session) -> MetricsCompleteResponse | None:
    """Obtiene una métrica específica por su ID"""
    metric = db.query(Metrics).filter(Metrics.id == metric_id).first()
    if not metric:
        return None
    return MetricsCompleteResponse.model_validate(metric)


def getPossibleMetricValue(
    possible_value_id: int, db: Session
) -> PossibleMetricValueResponse | None:
    """Obtiene un valor posible específico por su ID"""
    value = (
        db.query(PossibleMetricValue)
        .filter(PossibleMetricValue.id == possible_value_id)
        .first()
    )
    if not value:
        return None
    return PossibleMetricValueResponse.model_validate(value)


def getMetricValue(metric_value_id: int, db: Session) -> MetricsValueResponse | None:
    """Obtiene un valor de métrica específico por su ID"""
    metric_value = (
        db.query(MetricsValue).filter(MetricsValue.id == metric_value_id).first()
    )
    if not metric_value:
        return None
    return MetricsValueResponse.model_validate(metric_value)


def getLatestMetricValue(metric_id: int, db: Session) -> MetricsValueResponse | None:
    """Obtiene el valor más reciente registrado para una métrica específica"""
    metric_value = (
        db.query(MetricsValue)
        .filter(MetricsValue.metric_id == metric_id)
        .order_by(MetricsValue.timestamp.desc())
        .first()
    )
    if not metric_value:
        return None
    return MetricsValueResponse.model_validate(metric_value)


def checkIfMetricValueWasSet(
    db: Session,
    metric: Metrics | None = None,
    metric_id: int | None = None,
    datetime_to_check: datetime = datetime.now(timezone.utc),
) -> bool:
    if not metric and not metric_id:
        return False
    if metric is None:
        metric = db.query(Metrics).filter(Metrics.id == metric_id).first()
    if metric is None:
        return False
    latest_value = getLatestMetricValue(metric.id, db)
    if latest_value is None:
        return False
    ts = latest_value.timestamp
    if metric.frequency == FrequencyEnum.daily:
        return ts.date() == datetime_to_check.date()
    elif metric.frequency == FrequencyEnum.weekly:
        return (
            ts.isocalendar().year == datetime_to_check.isocalendar().year
            and ts.isocalendar().week == datetime_to_check.isocalendar().week
        )
    elif metric.frequency == FrequencyEnum.monthly:
        return ts.year == datetime_to_check.year and ts.month == datetime_to_check.month
    elif metric.frequency == FrequencyEnum.yearly:
        return ts.year == datetime_to_check.year
    return False


def checkIfAllMetricValuesWereSet(
    db: Session, datetime_to_check: datetime = datetime.now(timezone.utc)
) -> list[tuple[int, bool]]:
    """Verifica todas las métricas que tienen ask=True y devuelve una lista de tuplas con el ID de la métrica y un booleano indicando si se ha alcanzado su valor dentro del plazo de tiempo definido por su frecuencia"""
    metrics = db.query(Metrics).filter(Metrics.ask).all()
    results = []
    for metric in metrics:
        result = checkIfMetricValueWasSet(
            db, metric=metric, metric_id=None, datetime_to_check=datetime_to_check
        )
        results.append((metric.id, result))
    return results
