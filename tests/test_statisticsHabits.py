from datetime import datetime, timedelta
from io import BytesIO

from sqlalchemy.orm import Session

from app.models import Habit, HabitRecord
from app.models.event import FrequencyEnum
from app.schemas.habitsStatistics import HabitStatisticsRequest
from app.services.habitsStatisticsService import (
    calculateHabitStatistics,
    calculateSimpleHabitStatistics,
    generateImageFromSimpleStatistics,
    generateImageFromStatistics,
)

print("=== Tests Habits statistics ===")


def create_habit_with_records(
    habit_name: str,
    start_date: datetime,
    end_date: datetime,
    frequencyQuantity: int,
    validAmount: int,
    booleanMetric: bool,
    db: Session,
) -> int:
    # Creamos un hábito y devolvemos su id
    order = db.query(Habit).count() + 1  # Para asegurar un orden único
    habit = Habit(
        name=habit_name,
        booleanMetric=booleanMetric,
        frequencyQuantity=frequencyQuantity,
        frequency=FrequencyEnum.daily,
        order=order,
    )
    db.add(habit)
    db.commit()
    db.refresh(habit)

    # Creamos registros para el hábito
    current_date = start_date
    valid = 0  # Cuantos validos llevamos
    while current_date <= end_date:
        if valid < validAmount:
            record = HabitRecord(
                habit_id=habit.id, date=current_date, completion=frequencyQuantity
            )
            valid += 1
        else:
            record = HabitRecord(
                habit_id=habit.id, date=current_date, completion=0
            )  # No completado
        db.add(record)
        current_date += timedelta(days=1)  # Incrementamos un día

    db.commit()
    return habit.id


date = datetime.fromisoformat("2024-06-01T12:00:00+00:00")


def test_simple_statistics(db_session: Session):
    # Generamos muchos datos en masa
    start_date = date
    end_date = date + timedelta(days=30)
    valid1 = 25
    id1 = create_habit_with_records(
        "Test Habit",
        start_date,
        end_date,
        5,
        valid1,
        False,
        db_session,
    )  # De 31: 25 seran validos
    valid2 = 15
    id2 = create_habit_with_records(
        "Test Habit 2",
        start_date,
        end_date,
        4,
        valid2,
        True,
        db_session,
    )  # De 31: 15 seran validos
    valid3 = 31
    id3 = create_habit_with_records(
        "Test Habit 3",
        start_date,
        end_date,
        3,
        valid3,
        False,
        db_session,
    )  # De 31: 31 seran validos
    list_ids = [id1, id2, id3]
    request = HabitStatisticsRequest(
        habit_ids=list_ids, start_date=start_date, end_date=end_date
    )
    response = calculateSimpleHabitStatistics(request=request, db=db_session)

    assert response is not None
    assert len(response.statistics) == 3
    assert response.start_date == start_date
    assert response.end_date == end_date
    assert response.statistics[id1] == valid1
    assert response.statistics[id2] == valid2
    assert response.statistics[id3] == valid3

    imageBinary = generateImageFromSimpleStatistics(response, db_session)
    assert imageBinary is not None
    assert isinstance(imageBinary, BytesIO)


def test_calculate_habit_statistics(db_session: Session):
    # Generamos muchos datos en masa
    start_date = date
    end_date = date + timedelta(days=30)
    end_date2 = end_date + timedelta(days=2)
    valid1 = 12
    id1 = create_habit_with_records(
        "Test Habit",
        start_date,
        end_date,
        5,
        valid1,
        False,
        db_session,
    )  # De 31: 12 seran validos
    valid2 = 17
    id2 = create_habit_with_records(
        "Test Habit 2",
        start_date,
        end_date,
        4,
        valid2,
        True,
        db_session,
    )  # De 31: 17 seran validos
    valid3 = 31
    id3 = create_habit_with_records(
        "Test Habit 3",
        start_date,
        end_date,
        3,
        valid3,
        False,
        db_session,
    )  # De 31: 31 seran validos
    list_ids = [id1, id2, id3]
    request = HabitStatisticsRequest(
        habit_ids=list_ids, start_date=start_date, end_date=end_date2
    )  # Rellenamos 31 pero pedimos 33
    response = calculateHabitStatistics(request=request, db=db_session)

    assert response is not None
    assert response.start_date == start_date
    assert response.end_date == end_date2

    start_date_no_tz = start_date.replace(tzinfo=None)

    list1 = response.statistics[id1]
    assert len(list1) == 31  # Rellenados 31
    assert list1[0].date == start_date_no_tz
    assert list1[0].count == 5
    assert list1[30].count != 5

    list2 = response.statistics[id2]
    assert len(list2) == 31
    assert list2[0].date == start_date_no_tz
    assert list2[0].count  # Boolean metric
    assert not list2[30].count

    list3 = response.statistics[id3]
    assert len(list3) == 31
    assert list3[0].date == start_date_no_tz
    assert list3[0].count == 3
    assert list3[30].count == 3

    imageBinary = generateImageFromStatistics(response, db_session)
    assert imageBinary is not None
    assert isinstance(imageBinary, BytesIO)
