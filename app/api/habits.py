"""
CRUD de habitos
"""

from io import BytesIO
from typing import Iterable

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.habits import HabitRecordResponse
from app.services import habitsService, habitsStatisticsService

router = APIRouter(prefix="/habits", tags=["habits"])


class ListHabitRecordsResponse(BaseModel):
    habit_records: list[HabitRecordResponse]
    skip: int
    limit: int


class ListHabitResponse(BaseModel):
    habits: list[habitsService.HabitResponse]
    skip: int
    limit: int


class Base64ImagePng(StreamingResponse):
    media_type: str = "image/png"


def read_image(binary_image) -> BytesIO:
    return BytesIO(binary_image)


# region Post


@router.post(
    "/",
    response_model=habitsService.HabitResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_habit",
)
def create_habit(
    habit: habitsService.HabitCreate, db: Session = Depends(get_db)
) -> habitsService.HabitResponse:
    """Crea un nuevo habito, si no recibe un orden se elegira automaticamente"""
    try:
        db_habit = habitsService.createHabit(habit, db)
        return db_habit
    except habitsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/{habit_id}/record",
    response_model=habitsService.HabitRecordCreate,
    status_code=status.HTTP_200_OK,
    operation_id="record_habit",
)
def record_habit(
    habit_id: int,
    record: habitsService.HabitRecordCreate,
    db: Session = Depends(get_db),
) -> habitsService.HabitRecordResponse:
    """Registra la complecion de un habito"""
    record.habit_id = habit_id
    db_habit_record = habitsService.createHabitRecord(record, db)
    return db_habit_record


# region Get


@router.get(
    "/{habit_id}/record",
    response_model=ListHabitRecordsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_habit_records",
)
def get_habit_records(
    habit_id: int, skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> ListHabitRecordsResponse:
    """Obtiene los registros de un habito"""
    lista = ListHabitRecordsResponse(
        skip=skip,
        limit=limit,
        habit_records=habitsService.listHabitRecords(
            habit_id, skip=skip, limit=limit, db=db
        ),
    )

    return lista


@router.get(
    "/",
    response_model=ListHabitResponse,
    status_code=status.HTTP_200_OK,
    operation_id="list_habits",
)
def list_habits(
    skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> ListHabitResponse:
    """Obtiene una lista de habitos"""
    lista = ListHabitResponse(
        skip=skip,
        limit=limit,
        habits=habitsService.listHabits(skip=skip, limit=limit, db=db),
    )

    return lista


@router.get(
    "/{id}",
    response_model=habitsService.HabitResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_habit_by_id",
)
def get_habit_by_id(
    id: int, db: Session = Depends(get_db)
) -> habitsService.HabitResponse:
    """Obtiene un habito por su ID"""
    db_habit = habitsService.getHabit(id, db)
    if db_habit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found"
        )
    return db_habit


@router.get(
    "/record/{record_id}",
    response_model=habitsService.HabitRecordResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_habit_record_by_id",
)
def get_habit_record_by_id(
    record_id: int, db: Session = Depends(get_db)
) -> habitsService.HabitRecordResponse:
    """Obtiene un registro de habito por su ID"""
    db_record = habitsService.getHabitRecord(record_id, db)
    if db_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Habit record not found"
        )
    return db_record


# region Update


@router.put(
    "/{habit_id}",
    response_model=habitsService.HabitResponse,
    status_code=status.HTTP_200_OK,
    operation_id="update_habit",
)
def update_habit(
    habit_id: int,
    habit: habitsService.HabitUpdate,
    db: Session = Depends(get_db),
) -> habitsService.HabitResponse:
    """Actualiza un habito existente"""
    try:
        db_habit = habitsService.updateHabit(habit_id, habit, db)
        if db_habit is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found"
            )
        return db_habit
    except habitsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put(
    "/record/{record_id}",
    response_model=habitsService.HabitRecordResponse,
    status_code=status.HTTP_200_OK,
    operation_id="update_habit_record",
)
def update_habit_record(
    record_id: int,
    record: habitsService.HabitRecordUpdate,
    db: Session = Depends(get_db),
) -> habitsService.HabitRecordResponse:
    """Actualiza un registro de habito existente"""
    try:
        db_record = habitsService.updateHabitRecord(record_id, record, db)
        if db_record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Habit record not found"
            )
        return db_record
    except habitsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# region Delete


@router.delete(
    "/{habit_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_habit",
)
def delete_habit(habit_id: int, db: Session = Depends(get_db)) -> None:
    """Elimina un habito existente"""
    success = habitsService.deleteHabit(habit_id, db)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Habit not found"
        )
    return None


@router.delete(
    "/record/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_habit_record",
)
def delete_habit_record(record_id: int, db: Session = Depends(get_db)) -> None:
    """Elimina un registro de habito existente"""
    success = habitsService.deleteHabitRecord(record_id, db)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Habit record not found"
        )
    return None


# region Statistics


@router.post(
    "/statistics/simple",
    response_model=habitsStatisticsService.HabitStatisticsSimpleResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_habit_statistics_simple",
)
def get_habit_statistics_simple(
    request: habitsStatisticsService.HabitStatisticsRequest,
    db: Session = Depends(get_db),
) -> habitsStatisticsService.HabitStatisticsSimpleResponse:
    """
    Dado una lista de habitos y dos fechas, devuelve un diccionario
    con key la id y value el número de veces que se ha cumplido el hábito en el periodo
    """
    try:
        stats = habitsStatisticsService.calculateSimpleHabitStatistics(request, db)
    except habitsStatisticsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return stats


@router.post(
    "/statistics/simple/image",
    response_class=Base64ImagePng,
    status_code=status.HTTP_200_OK,
    operation_id="get_image_habit_statistics_simple",
)
def get_image_habit_statistics_simple(
    request: habitsStatisticsService.HabitStatisticsRequest,
    db: Session = Depends(get_db),
) -> Iterable[bytes]:
    """
    Dado una lista de habitos y dos fechas, devuelve una grafica
    con el número que se ha cumplido el hábito/s en el periodo
    """
    try:
        stats = habitsStatisticsService.calculateSimpleHabitStatistics(request, db)
    except habitsStatisticsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    image = habitsStatisticsService.generateImageFromSimpleStatistics(stats, db)
    with read_image(image) as image_file:
        for chunk in image_file:
            yield chunk


@router.post(
    "/statistics/medium",
    response_model=habitsStatisticsService.HabitStatisticsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_habit_statistics_medium",
)
def get_habit_statistics_medium(
    request: habitsStatisticsService.HabitStatisticsRequest,
    db: Session = Depends(get_db),
) -> habitsStatisticsService.HabitStatisticsResponse:
    """
    Dado una lista de habitos y dos fechas, devuelve un diccionario
    con key la id y una lista de fecha y valor, permite agrupar daily,weekly,montly o yearly
    el valor indica cuantas veces se ha realizado, no si se ha cumplido la cuota
    """
    try:
        stats = habitsStatisticsService.calculateHabitStatistics(request, db)
    except habitsStatisticsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return stats


@router.post(
    "/statistics/medium/image",
    response_class=Base64ImagePng,
    status_code=status.HTTP_200_OK,
    operation_id="get_image_habit_statistics_medium",
)
def get_image_habit_statistics_medium(
    request: habitsStatisticsService.HabitStatisticsRequest,
    db: Session = Depends(get_db),
) -> Iterable[bytes]:
    """
    Dado una lista de habitos y dos fechas, devuelve una grafica
    con la evolución del hábito/s en el periodo
    """
    try:
        stats = habitsStatisticsService.calculateHabitStatistics(request, db)
    except habitsStatisticsService.HabitsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    image = habitsStatisticsService.generateImageFromStatistics(stats, db)
    with read_image(image) as image_file:
        for chunk in image_file:
            yield chunk
