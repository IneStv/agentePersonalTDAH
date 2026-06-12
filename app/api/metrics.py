"""
CRUD metricas.
"""

from typing import Iterable

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

import app.services.metricsService as metricsService
import app.services.metricsStatisticsService as metricsStatisticsService
from app.api.habits import Base64ImagePng, read_image
from app.core.database import get_db
from app.schemas import (
    MetricsCreate,
    MetricsResponse,
    MetricsUpdate,
    MetricsValueCreate,
    PossibleMetricValueCreate,
    PossibleMetricValueUpdate,
)
from app.schemas.metrics import (
    MetricsCompleteResponse,
    MetricsValueResponse,
    MetricsValueUpdate,
    PossibleMetricValueResponse,
)

router = APIRouter(prefix="/metrics", tags=["metrics"])

# region List Responses


class ListMetricsResponse(BaseModel):
    metrics: list[MetricsResponse]
    skip: int
    limit: int


class ListPossibleMetricValuesResponse(BaseModel):
    possibles: list[PossibleMetricValueResponse]
    skip: int
    limit: int


class ListMetricsValuesResponse(BaseModel):
    values: list[MetricsValueResponse]
    skip: int
    limit: int


class ListMetricsValuesNotMetResponse(BaseModel):
    values: list[int]


class MetricBooleanResponse(BaseModel):
    metric_id: int
    met: bool


# region Metrics


@router.post(
    "/",
    response_model=MetricsResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_metric",
)
def create_metric(metric: MetricsCreate, db: Session = Depends(get_db)):
    """
    Crea una nueva métrica, opcionalmente con posibles valores generados automáticamente.
    presentation: arriba-izquierda,arriba-derecha,abajo-izquierda,abajo-derecha,izquierda,derecha,arriba o abajo"
    ask: Si es true se le preguntará al usuario si durante el periodo anterior no establecio un valor a la metrica
    frequency: "diaria", "semanal", "mensual" o "anual"
    """
    try:
        return metricsService.createMetric(metric, db)
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put(
    "/{metric_id}", response_model=MetricsResponse, operation_id="update_metric"
)
def update_metric(
    metric_id: int, metric: MetricsUpdate, db: Session = Depends(get_db)
) -> MetricsResponse:
    """Actualiza una métrica existente"""
    try:
        db_metric = metricsService.updateMetric(metric_id, metric, db)
        if db_metric is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Metric not found"
            )
        return db_metric
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/{metric_id}", status_code=status.HTTP_204_NO_CONTENT, operation_id="delete_metric"
)
def delete_metric(metric_id: int, db: Session = Depends(get_db)):
    """Elimina una métrica existente"""
    try:
        deleted = metricsService.deleteMetric(metric_id, db)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Metric not found"
            )
        else:
            return {"detail": "Metric deleted successfully"}
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/{metric_id}", response_model=MetricsCompleteResponse, operation_id="read_metric"
)
def read_metric(
    metric_id: int, db: Session = Depends(get_db)
) -> MetricsCompleteResponse:
    """Obtiene una métrica por su ID, incluyendo sus posibles valores y valores asociados"""
    db_metric = metricsService.getMetric(metric_id, db)
    if db_metric is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Metric not found"
        )
    return db_metric


@router.get("/", response_model=ListMetricsResponse, operation_id="list_metrics")
def list_metrics(
    skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> ListMetricsResponse:
    """Obtiene todas las métricas"""
    if limit < 1 or skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skip must be >= 0 and limit must be > 0",
        )
    return ListMetricsResponse(
        metrics=metricsService.listMetrics(skip, limit, db), skip=skip, limit=limit
    )


# region Possible y Values
@router.post(
    "/{metric_id}/possible_values",
    response_model=PossibleMetricValueResponse,
    operation_id="create_possible_metric_value",
)
def create_possible_metric_value(
    metric_id: int,
    possible_value: PossibleMetricValueCreate,
    db: Session = Depends(get_db),
) -> PossibleMetricValueResponse:
    """Crea un nuevo posible valor para una métrica existente"""
    try:
        possible_value.metric_id = metric_id
        db_possible = metricsService.createPossibleMetricValue(possible_value, db)
        return db_possible
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/{metric_id}/values",
    response_model=MetricsValueResponse,
    operation_id="create_metric_value",
)
def create_metric_value(
    metric_id: int, metric_value: MetricsValueCreate, db: Session = Depends(get_db)
) -> MetricsValueResponse:
    """Crea un nuevo valor para una métrica existente"""
    try:
        metric_value.metric_id = metric_id
        db_value = metricsService.createMetricValue(metric_value, db)
        return db_value
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put(
    "/possible_values/{possible_value_id}",
    response_model=PossibleMetricValueResponse,
    operation_id="update_possible_metric_value",
)
def update_possible_metric_value(
    possible_value_id: int,
    possible_value: PossibleMetricValueUpdate,
    db: Session = Depends(get_db),
) -> PossibleMetricValueResponse:
    """Actualiza un posible valor existente"""
    try:
        db_possible = metricsService.updatePossibleMetricValue(
            possible_value_id, possible_value, db
        )
        if db_possible is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Possible value not found"
            )
        return db_possible
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/values/{value_id}", response_model=MetricsValueResponse)
def update_metric_value(
    value_id: int,
    metric_value: MetricsValueUpdate,
    db: Session = Depends(get_db),
    operation_id="update_metric_value",
) -> MetricsValueResponse:
    """Actualiza un valor existente"""
    try:
        db_value = metricsService.updateMetricValue(value_id, metric_value, db)
        if db_value is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Metric value not found"
            )
        return db_value
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/possible_values/{possible_value_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_possible_metric_value",
)
def delete_possible_metric_value(possible_value_id: int, db: Session = Depends(get_db)):
    """Elimina un posible valor existente"""
    try:
        deleted = metricsService.deletePossibleMetricValue(possible_value_id, db)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Possible value not found"
            )
        else:
            return {"detail": "Possible value deleted successfully"}
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/values/{value_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_metric_value",
)
def delete_metric_value(value_id: int, db: Session = Depends(get_db)):
    """Elimina un valor existente"""
    try:
        deleted = metricsService.deleteMetricValue(value_id, db)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Metric value not found"
            )
        else:
            return {"detail": "Metric value deleted successfully"}
    except metricsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/possible_values/{possible_value_id}",
    response_model=PossibleMetricValueResponse,
    operation_id="read_possible_metric_value",
)
def read_possible_metric_value(
    possible_value_id: int, db: Session = Depends(get_db)
) -> PossibleMetricValueResponse:
    """Obtiene un posible valor por su ID"""
    db_possible = metricsService.getPossibleMetricValue(possible_value_id, db)
    if db_possible is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Possible value not found"
        )
    return db_possible


@router.get(
    "/values/{value_id}",
    response_model=MetricsValueResponse,
    operation_id="read_metric_value",
)
def read_metric_value(
    value_id: int, db: Session = Depends(get_db)
) -> MetricsValueResponse:
    """Obtiene un valor por su ID"""
    db_value = metricsService.getMetricValue(value_id, db)
    if db_value is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Metric value not found"
        )
    return db_value


@router.get(
    "/{metric_id}/possible_values",
    response_model=ListPossibleMetricValuesResponse,
    operation_id="list_possible_metric_values",
)
def list_possible_metric_values(
    metric_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
) -> ListPossibleMetricValuesResponse:
    """Obtiene todos los posibles valores de una métrica"""
    possibles = metricsService.listPossibleMetricValues(metric_id, skip, limit, db)
    return ListPossibleMetricValuesResponse(possibles=possibles, skip=skip, limit=limit)


@router.get(
    "/{metric_id}/values",
    response_model=ListMetricsValuesResponse,
    operation_id="list_metric_values",
)
def list_metric_values(
    metric_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
) -> ListMetricsValuesResponse:
    """Obtiene todos los valores de una métrica"""
    values = metricsService.listMetricValues(metric_id, skip, limit, db)
    return ListMetricsValuesResponse(values=values, skip=skip, limit=limit)


@router.get(
    "/set",
    response_model=ListMetricsValuesNotMetResponse,
    operation_id="check_all_metric_values",
)
def check_all_metric_values(
    db: Session = Depends(get_db),
) -> ListMetricsValuesNotMetResponse:
    """
    Comprueba si se ha guardado un valor para cada métrica en su ultimo periodo.
    Devuelve una lista de IDs de las métricas que no han cumplido esta condición.
    """
    list = metricsService.checkIfAllMetricValuesWereSet(db=db)
    # Devolvemos solo los IDs de las métricas que no se cumplieron
    return ListMetricsValuesNotMetResponse(
        values=[metric_id for metric_id, met in list if not met]
    )


@router.get(
    "/set/{metric_id}",
    response_model=MetricBooleanResponse,
    operation_id="check_metric_value",
)
def check_metric_value_set(
    metric_id: int, db: Session = Depends(get_db)
) -> MetricBooleanResponse:
    """
    Comprueba si se ha guardado un valor para una métrica en su ultimo periodo.
    Devuelve true si se ha guardado un valor, false en caso contrario o si no existe la metrica.
    """
    returned = MetricBooleanResponse(
        metric_id=metric_id,
        met=metricsService.checkIfMetricValueWasSet(metric_id=metric_id, db=db),
    )
    return returned


@router.post(
    "/statistics",
    response_model=metricsStatisticsService.MetricStatisticsSimpleResponse,
    operation_id="calculate_simple_metric_statistics",
)
def calculate_simple_metric_statistics(
    request: metricsStatisticsService.MetricStatisticsRequest,
    db: Session = Depends(get_db),
) -> metricsStatisticsService.MetricStatisticsSimpleResponse:
    """
    Calcula estadísticas simples para una métrica dada un rango de fechas.
    Devuelve la frecuencia de cada posible valor dentro del rango especificado.
    La lisa es value_id, cantidad
    """
    try:
        return metricsStatisticsService.calculateSimpleMetricStatistics(
            request=request, db=db
        )
    except metricsStatisticsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/statistics/image",
    response_class=Base64ImagePng,
    operation_id="get_image_simple_metric_statistics",
)
def get_image_simple_metric_statistics(
    request: metricsStatisticsService.MetricStatisticsRequest,
    db: Session = Depends(get_db),
) -> Iterable[bytes]:
    """
    Calcula estadísticas simples para una métrica dada un rango de fechas y devuelve una imagen con la gráfica.
    Devuelve la frecuencia de cada posible valor dentro del rango especificado.
    """
    try:
        stats = metricsStatisticsService.calculateSimpleMetricStatistics(
            request=request, db=db
        )
        image = metricsStatisticsService.generateImageFromSimpleMetricStatistics(
            request=stats, db=db
        )
        with read_image(image) as image_file:
            for chunk in image_file:
                yield chunk
    except metricsStatisticsService.MetricsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
