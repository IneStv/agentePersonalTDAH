# test/test_metrics.py
from datetime import datetime, timedelta, timezone

from pydantic_core.core_schema import date_schema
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
    checkIfAllMetricValuesWereSet,
    checkIfMetricValueWasSet,
    createMetric,
    createMetricValue,
    createPossibleMetricValue,
    deleteMetric,
    deleteMetricValue,
    deletePossibleMetricValue,
    getLatestMetricValue,
    getMetric,
    getMetricValue,
    getPossibleMetricValue,
    listMetrics,
    listMetricValues,
    listPossibleMetricValues,
    updateMetric,
    updateMetricValue,
    updatePossibleMetricValue,
)

print("=== Tests Metrics ===")

date = datetime.fromisoformat("2024-06-01T12:00:00+00:00")


def create_metric(db: Session, name: str = "Test Metric", ask: bool = True) -> Metrics:
    """Crea una métrica de prueba en la base de datos"""
    metric = Metrics(
        name=name,
        frequency=FrequencyEnum.daily.value,
        presentation=PresentationEnum.abajo.value,
        ask=ask,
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


def create_metric_value(
    db: Session, metric_id: int, value_id: int, timestamp: datetime
) -> MetricsValue:
    """Crea un valor de métrica de prueba en la base de datos"""
    metric_value = MetricsValue(
        metric_id=metric_id, value_id=value_id, timestamp=timestamp
    )
    db.add(metric_value)
    db.commit()
    db.refresh(metric_value)
    return metric_value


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
        timestamp=date,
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

    date1 = date
    date2 = date + timedelta(days=1, seconds=1)
    date3 = date + timedelta(days=2, seconds=2)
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


def test_get_metric_not_found(db_session: Session):
    """Prueba la obtención de una métrica que no existe"""
    response = getMetric(9999, db_session)  # ID que no existe
    assert response is None  # Debe retornar None si no se encuentra la métrica


def test_update_possible_metric_value(db_session: Session):
    """Prueba la actualización de un valor posible de métrica"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(db_session, metric.id)

    update_data = PossibleMetricValueUpdate(
        value=10, name="Updated Possible Value", emoji="🥵", color="#ff0f00"
    )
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
    assert updated_possible_value.emoji == update_data.emoji
    assert updated_possible_value.color == update_data.color


def test_update_metric_value(db_session: Session):
    """Prueba la actualización de un valor de métrica"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(db_session, metric.id)
    metric_value_data = MetricsValueCreate(
        metric_id=metric.id, value_id=possible_value.id, timestamp=date
    )
    metric_value = createMetricValue(metric_value_data, db_session)

    new_possible_value = create_possible_metric_value(
        db_session, metric.id, value=20, name="New Possible Value"
    )
    update_data = MetricsValueUpdate(
        value_id=new_possible_value.id,
        timestamp=date + timedelta(days=1, seconds=1),
    )
    responseData = updateMetricValue(metric_value.id, update_data, db_session)
    assert responseData is not None  # Lo encuentra

    updated_metric_value = (
        db_session.query(MetricsValue).filter_by(id=metric_value.id).first()
    )

    assert updated_metric_value is not None
    assert updated_metric_value.value_id == update_data.value_id
    assert to_utc_ts(updated_metric_value.timestamp) == to_utc_ts(update_data.timestamp)


def test_delete_metric(db_session: Session):
    """Prueba la eliminación de una métrica"""
    createdMetric = create_metric(db_session)  # Creamos una métrica para eliminarla
    metric = db_session.query(Metrics).filter_by(id=createdMetric.id).first()
    assert metric is not None  # Verificamos que se creó correctamente
    # Eliminamos la metrica
    deleteMetric(metric.id, db_session)
    deleted_metric = db_session.query(Metrics).filter_by(id=metric.id).first()
    assert deleted_metric is None  # Verificamos que se eliminó correctamente


def test_delete_possible_metric_value(db_session: Session):
    """Prueba la eliminación de un valor posible de métrica"""
    # Creamos una métrica y un valor posible para eliminarlo
    createdMetric = create_metric(db_session)
    metric = (
        db_session.query(Metrics).filter_by(id=createdMetric.id).first()
    )  # Obtenemos la métrica creada
    assert metric is not None  # Verificamos que se creó
    createdPossibleValue = create_possible_metric_value(db_session, metric.id)
    possible_value = (
        db_session.query(PossibleMetricValue)
        .filter_by(id=createdPossibleValue.id)
        .first()
    )  # Obtenemos el valor posible creado
    assert possible_value is not None  # Verificamos que se creó correctamente
    # Eliminamos el valor posible
    deletePossibleMetricValue(possible_value.id, db_session)
    deleted_possible_value = (
        db_session.query(PossibleMetricValue).filter_by(id=possible_value.id).first()
    )
    assert deleted_possible_value is None  # Verificamos que se eliminó correctamente


def test_delete_metric_value(db_session: Session):
    """Prueba la eliminación de un valor de métrica"""
    # Creamos una métrica, un valor posible y un valor de métrica para eliminarlo
    createdMetric = create_metric(db_session)
    metric = (
        db_session.query(Metrics).filter_by(id=createdMetric.id).first()
    )  # Obtenemos la métrica creada
    assert metric is not None  # Verificamos que se creó
    createdPossibleValue = create_possible_metric_value(db_session, metric.id)
    possible_value = (
        db_session.query(PossibleMetricValue)
        .filter_by(id=createdPossibleValue.id)
        .first()
    )  # Obtenemos el valor posible creado
    assert possible_value is not None  # Verificamos que se creó correctamente

    createdMetricValue = create_metric_value(
        db_session,
        metric.id,
        possible_value.id,
        date,
    )
    metric_value = (
        db_session.query(MetricsValue).filter_by(id=createdMetricValue.id).first()
    )  # Obtenemos el valor de métrica creado
    assert metric_value is not None  # Verificamos que se creó correctamente
    # Eliminamos el valor de métrica
    deleteMetricValue(metric_value.id, db_session)
    deleted_metric_value = (
        db_session.query(MetricsValue).filter_by(id=metric_value.id).first()
    )
    assert deleted_metric_value is None  # Verificamos que se eliminó correctamente


def test_list_metrics(db_session: Session):
    """Prueba la obtención de todas las métricas"""
    # Creamos varias métricas para luego obtenerlas
    metric1 = create_metric(db_session, name="Metric 1")
    metric2 = create_metric(db_session, name="Metric 2")
    metric3 = create_metric(db_session, name="Metric 3")

    list_metrics_response = listMetrics(
        skip=0, limit=10, db=db_session
    )  # Obtenemos las métricas creadas
    assert list_metrics_response is not None
    assert len(list_metrics_response) == 3  # Deben haber solo las 3 metricas creadas

    # Verificamos que las métricas creadas estén en la lista de respuesta
    metric_ids = [metric.id for metric in list_metrics_response]
    assert metric1.id in metric_ids
    assert metric2.id in metric_ids
    assert metric3.id in metric_ids


def test_list_metrics_pagination(db_session: Session):
    """Prueba la paginación al obtener las métricas"""
    # Creamos varias métricas para luego obtenerlas con paginación
    metric1 = create_metric(db_session, name="Metric 1")
    metric2 = create_metric(db_session, name="Metric 2")
    metric3 = create_metric(db_session, name="Metric 3")
    metric4 = create_metric(db_session, name="Metric 4")

    # Obtenemos solo las primeras 2 métricas
    list_metrics_response = listMetrics(skip=1, limit=2, db=db_session)
    assert list_metrics_response is not None
    assert (
        len(list_metrics_response) == 2
    )  # Deben haber solo 2 métricas en la respuesta

    # Verificamos que las métricas 2 y 3  estén en la lista de respuesta
    metric_ids = [metric.id for metric in list_metrics_response]
    assert metric1.id not in metric_ids
    assert metric4.id not in metric_ids
    assert metric2.id in metric_ids
    assert metric3.id in metric_ids


def test_list_possible_metric_values(db_session: Session):
    """Prueba la obtención de todos los valores posibles de métrica para una métrica específica"""
    # Creamos una métrica y varios valores posibles para luego obtenerlos
    metric = create_metric(db_session, name="Metric 1")
    possible_value1 = create_possible_metric_value(
        db_session, metric.id, value=1, name="Possible Value 1"
    )
    possible_value2 = create_possible_metric_value(
        db_session, metric.id, value=2, name="Possible Value 2"
    )
    list_possible_values_response = listPossibleMetricValues(
        metric_id=metric.id, skip=0, limit=10, db=db_session
    )
    assert list_possible_values_response is not None
    assert (
        len(list_possible_values_response) == 2
    )  # Deben haber solo los 2 valores posibles creados
    possible_value_ids = [
        possible_value.id for possible_value in list_possible_values_response
    ]
    assert possible_value1.id in possible_value_ids
    assert possible_value2.id in possible_value_ids


def test_list_possible_metric_values_pagination(db_session: Session):
    """Prueba la paginación al obtener los valores posibles de métrica para una métrica específica"""
    # Creamos una métrica y varios valores posibles para luego obtenerlos con paginación
    metric = create_metric(db_session, name="Metric 1")
    possible_value1 = create_possible_metric_value(
        db_session, metric.id, value=1, name="Possible Value 1"
    )
    possible_value2 = create_possible_metric_value(
        db_session, metric.id, value=2, name="Possible Value 2"
    )
    possible_value3 = create_possible_metric_value(
        db_session, metric.id, value=3, name="Possible Value 3"
    )

    # Obtenemos solo los primeros 2 valores posibles
    list_possible_values_response = listPossibleMetricValues(
        metric_id=metric.id, skip=1, limit=2, db=db_session
    )
    assert list_possible_values_response is not None
    assert (
        len(list_possible_values_response) == 2
    )  # Deben haber solo 2 valores posibles en la respuesta

    # Verificamos que los valores posibles 2 y 3 estén en la lista de respuesta
    possible_value_ids = [
        possible_value.id for possible_value in list_possible_values_response
    ]
    assert possible_value1.id not in possible_value_ids
    assert possible_value2.id in possible_value_ids
    assert possible_value3.id in possible_value_ids


def test_list_metrics_values(db_session: Session):
    """Prueba la obtención de todos los valores de métrica"""
    # Creamos una métrica y varios valores de métrica para luego obtenerlos
    metric = create_metric(db_session, name="Metric 1")
    metric_value1 = create_metric_value(
        db_session,
        metric.id,
        create_possible_metric_value(db_session, metric.id).id,
        date,
    )
    metric_value2 = create_metric_value(
        db_session,
        metric.id,
        create_possible_metric_value(db_session, metric.id).id,
        date,
    )

    list_metrics_values_response = listMetricValues(
        metric_id=metric.id, skip=0, limit=10, db=db_session
    )  # Obtenemos los valores de métrica creados
    assert list_metrics_values_response is not None
    assert (
        len(list_metrics_values_response) == 2
    )  # Deben haber solo los 2 valores de métrica creados
    metric_value_ids = [
        metric_value.id for metric_value in list_metrics_values_response
    ]
    assert metric_value1.id in metric_value_ids
    assert metric_value2.id in metric_value_ids


def test_list_metrics_values_pagination(db_session: Session):
    """Prueba la paginación al obtener los valores de métrica"""
    # Creamos una métrica y varios valores de métrica para luego obtenerlos con paginación
    metric = create_metric(db_session, name="Metric 1")
    possible_metric_value = create_possible_metric_value(
        db_session, metric.id, value=1, name="Possible Value 1"
    )
    metric_value1 = create_metric_value(
        db_session,
        metric.id,
        possible_metric_value.id,
        date,
    )
    metric_value2 = create_metric_value(
        db_session,
        metric.id,
        possible_metric_value.id,
        date,
    )
    metric_value3 = create_metric_value(
        db_session,
        metric.id,
        possible_metric_value.id,
        date,
    )

    # Obtenemos solo los primeros 2 valores de métrica
    list_metrics_values_response = listMetricValues(
        metric_id=metric.id, skip=1, limit=2, db=db_session
    )
    assert list_metrics_values_response is not None
    assert (
        len(list_metrics_values_response) == 2
    )  # Deben haber solo 2 valores de métrica en la respuesta

    # Verificamos que los valores de métrica 2 y 3 estén en la lista de respuesta
    metric_value_ids = [
        metric_value.id for metric_value in list_metrics_values_response
    ]
    assert metric_value1.id not in metric_value_ids
    assert metric_value2.id in metric_value_ids
    assert metric_value3.id in metric_value_ids


def test_get_possible_metric_value(db_session: Session):
    """Prueba la obtención de un valor posible de métrica específico"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(db_session, metric.id)

    response = getPossibleMetricValue(possible_value.id, db_session)
    assert response is not None
    assert response.id == possible_value.id
    assert response.metric_id == possible_value.metric_id
    assert response.value == possible_value.value
    assert response.name == possible_value.name


def test_get_metric_value_not_found(db_session: Session):
    """Prueba la obtención de un valor de métrica que no existe"""
    response = getMetricValue(9999, db_session)  # ID que no existe
    assert response is None  # Debe retornar None si no se encuentra el valor de métrica


def test_get_metric_value(db_session: Session):
    """Prueba la obtención de un valor de métrica específico"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(db_session, metric.id)
    metric_value = create_metric_value(
        db_session,
        metric.id,
        possible_value.id,
        date,
    )

    response = getMetricValue(metric_value.id, db_session)
    assert response is not None
    assert response.id == metric_value.id
    assert response.metric_id == metric_value.metric_id
    assert response.value_id == metric_value.value_id
    assert to_utc_ts(response.timestamp) == to_utc_ts(metric_value.timestamp)


def test_get_possible_metric_value_not_found(db_session: Session):
    """Prueba la obtención de un valor posible de métrica que no existe"""
    response = getPossibleMetricValue(9999, db_session)  # ID que no existe
    assert (
        response is None
    )  # Debe retornar None si no se encuentra el valor posible de métrica


def test_get_latest_metric_value(db_session: Session):
    """Prueba la obtención del valor más reciente de una métrica específica"""
    metric = create_metric(db_session)
    possible_value1 = create_possible_metric_value(
        db_session, metric.id, value=1, name="Possible Value 1"
    )
    possible_value2 = create_possible_metric_value(
        db_session, metric.id, value=2, name="Possible Value 2"
    )

    date1 = date
    date2 = date + timedelta(days=1, seconds=1)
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

    createMetricValue(metric_value_data1, db_session)
    createMetricValue(metric_value_data2, db_session)

    response = getLatestMetricValue(metric.id, db_session)
    assert response is not None
    assert response.metric_id == metric.id
    assert response.value_id == possible_value2.id
    assert to_utc_ts(response.timestamp) == to_utc_ts(date2)


def test_check_if_metric_value_was_met(db_session: Session):
    """Prueba la función checkIfMetricValueWasMet para verificar si se cumplió un valor específico de métrica"""
    metric = create_metric(db_session)
    possible_value = create_possible_metric_value(
        db_session, metric.id, value=1, name="Possible Value 1"
    )
    metric_value_data = MetricsValueCreate(
        metric_id=metric.id,
        value_id=possible_value.id,
        timestamp=date,
    )
    metric_value = createMetricValue(metric_value_data, db_session)
    assert (
        metric_value is not None
    )  # Verificamos que se creó el valor de métrica correctamente
    # Verificamos que se alcazo el dia de hoy el valor de métrica creado
    assert checkIfMetricValueWasSet(
        metric_id=metric.id,
        db=db_session,
        datetime_to_check=date,
    )
    assert checkIfMetricValueWasSet(
        metric=metric, db=db_session, datetime_to_check=date
    )
    # Verificamos que al dia siguiente no se alcazo el valor de métrica creado
    assert not checkIfMetricValueWasSet(
        metric_id=metric.id, db=db_session, datetime_to_check=(date + timedelta(days=1))
    )
    assert not checkIfMetricValueWasSet(
        metric=metric, db=db_session, datetime_to_check=(date + timedelta(days=1))
    )


def test_check_if_all_metric_values_were_set(db_session: Session):
    """Prueba la función checkIfAllMetricValuesWereSet para verificar si se aplico el ultimo en todos"""
    metric1 = create_metric(db_session)
    metric2 = create_metric(db_session)
    metric3 = create_metric(db_session, ask=False)
    possible_value1 = create_possible_metric_value(
        db_session, metric1.id, value=1, name="Possible Value 1"
    )
    possible_value2 = create_possible_metric_value(
        db_session, metric2.id, value=2, name="Possible Value 2"
    )
    possible_value3 = create_possible_metric_value(
        db_session, metric3.id, value=3, name="Possible Value 3"
    )
    create_metric_value(
        db=db_session,
        metric_id=metric1.id,
        value_id=possible_value1.id,
        timestamp=date,
    )
    create_metric_value(
        db=db_session,
        metric_id=metric2.id,
        value_id=possible_value2.id,
        timestamp=date + timedelta(days=1),
    )
    create_metric_value(
        db=db_session,
        metric_id=metric3.id,
        value_id=possible_value3.id,
        timestamp=date + timedelta(days=1),
    )
    date_to_check = date + timedelta(days=1, seconds=1)
    list: list[tuple[int, bool]] = checkIfAllMetricValuesWereSet(
        db=db_session, datetime_to_check=date_to_check
    )
    assert len(list) == 2
    assert (metric1.id, False) in list  # Se puso ayer pero no hoy
    assert (metric2.id, True) in list  # Se puso hoy
    assert (metric3.id, True) not in list  # Metric3 no debe estar en la lista
    assert (metric3.id, False) not in list
