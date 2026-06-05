from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.event import FrequencyEnum, Habit, PresentationEnum
from app.schemas.habits import HabitCreate, HabitRecordCreate
from app.services.habitsService import createHabit, createHabitRecord

print("\n=== Tests Habitos ===")


def create_habit(db: Session, habit_data: HabitCreate) -> Habit:
    # Crea un nuevo hábito en la base de datos, sin dependencias
    db_habit = Habit(
        name=habit_data.name,
        description=habit_data.description,
        frequency=habit_data.frequency,
        frequencyQuantity=habit_data.frequencyQuantity,
        presentation=habit_data.presentation,
        emoji=habit_data.emoji,
        booleanMetric=habit_data.booleanMetric,
        order=habit_data.order,
    )
    db.add(db_habit)
    db.commit()
    db.refresh(db_habit)
    return db_habit


date = datetime.fromisoformat("2024-06-01T12:00:00+00:00")


def test_create_habit(db_session: Session):
    print("\nTest: Crear hábito")
    habit_data = HabitCreate(
        name="Ejercicio",
        description="Hacer ejercicio físico",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="💪",
        booleanMetric=True,
        order=0,
    )
    habit_response = createHabit(habit_data, db_session)
    print("Hábito creado:", habit_response)
    assert habit_response.name == habit_data.name
    assert habit_response.description == habit_data.description
    assert habit_response.frequency == habit_data.frequency
    assert habit_response.frequencyQuantity == habit_data.frequencyQuantity
    assert habit_response.presentation == habit_data.presentation
    assert habit_response.emoji == habit_data.emoji
    assert habit_response.booleanMetric == habit_data.booleanMetric


def test_create_habit_record(db_session: Session):
    print("\nTest: Crear registro de hábito")
    # Primero, crea un hábito para asociar el registro
    habit_data = HabitCreate(
        name="Leer",
        description="Leer un libro",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="📚",
        booleanMetric=True,
        order=1,
    )
    habit = create_habit(db_session, habit_data)

    record_data = HabitRecordCreate(
        habit_id=habit.id,
        date=date,
        completion=True,
    )
    record_response = createHabitRecord(record_data, db_session)
    print("Registro de hábito creado:", record_response)
    assert record_response.habit_id == record_data.habit_id
    # Pasamos a utc
    record_date_utc = record_response.date.replace(tzinfo=timezone.utc)
    assert record_date_utc == record_data.date
    assert record_response.completion == record_data.completion
