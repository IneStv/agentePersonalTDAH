from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.event import FrequencyEnum, Habit, HabitRecord, PresentationEnum
from app.schemas.habits import (
    HabitCreate,
    HabitRecordCreate,
    HabitRecordUpdate,
    HabitUpdate,
)
from app.services.habitsService import (
    createHabit,
    createHabitRecord,
    deleteHabit,
    deleteHabitRecord,
    getHabit,
    getHabitRecord,
    listHabitRecords,
    listHabits,
    updateHabit,
    updateHabitRecord,
)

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


def create_habit_record(db: Session, record_data: HabitRecordCreate):
    if record_data.date is None:
        pass
    elif record_data.date.tzinfo is None:
        record_data.date = record_data.date.replace(tzinfo=timezone.utc)
    elif record_data.date.tzinfo != timezone.utc:
        record_data.date = record_data.date.astimezone(timezone.utc)

    db_record = HabitRecord(
        habit_id=record_data.habit_id,
        date=record_data.date,
        completion=record_data.completion,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


date = datetime.fromisoformat("2024-06-01T12:00:00+00:00")


def test_create_habit(db_session: Session):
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
    habit = db_session.query(Habit).filter(Habit.id == habit_response.id).first()
    assert habit is not None
    assert habit.name == habit_data.name == habit_response.name
    assert habit.description == habit_data.description == habit_response.description
    assert habit.frequency == habit_data.frequency == habit_response.frequency
    assert (
        habit.frequencyQuantity
        == habit_data.frequencyQuantity
        == habit_response.frequencyQuantity
    )
    assert habit.presentation == habit_data.presentation == habit_response.presentation
    assert habit.emoji == habit_data.emoji == habit_response.emoji
    assert (
        habit.booleanMetric == habit_data.booleanMetric == habit_response.booleanMetric
    )


def test_create_habit_record(db_session: Session):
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
    record = (
        db_session.query(HabitRecord)
        .filter(HabitRecord.id == record_response.id)
        .first()
    )
    assert record is not None

    assert record.habit_id == record_data.habit_id == record_response.habit_id
    # Pasamos a utc
    record_date_utc = record.date.replace(tzinfo=timezone.utc)
    assert (
        record_date_utc
        == record_data.date
        == record_response.date.replace(tzinfo=timezone.utc)
    )
    assert record.completion == record_data.completion == record_response.completion


def test_update_habit(db_session: Session):
    # Crear un hábito para actualizar
    habit_data = HabitCreate(
        name="Meditar",
        description="Meditar por 10 minutos",
        frequency=FrequencyEnum.weekly,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="💆",
        booleanMetric=True,
        order=2,
    )
    habit = create_habit(db_session, habit_data)

    # Actualizar el hábito
    updated_data = HabitUpdate(
        name="Meditar",
        description="Meditar por 15 minutos",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=2,
        presentation=PresentationEnum.arriba,
        emoji="🧘",
        booleanMetric=False,
    )
    habit_response = updateHabit(habit.id, updated_data, db_session)
    assert habit_response is not None
    assert habit_response.description == updated_data.description
    assert habit_response.frequency == updated_data.frequency
    assert habit_response.frequencyQuantity == updated_data.frequencyQuantity
    assert habit_response.presentation == updated_data.presentation
    assert habit_response.emoji == updated_data.emoji
    assert habit_response.booleanMetric == updated_data.booleanMetric


def test_update_habit_not_found(db_session: Session):
    # Intentar actualizar un hábito que no existe
    updated_data = HabitUpdate(
        name="No existe",
        description="Este hábito no existe",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="❌",
        booleanMetric=True,
    )
    habit_response = updateHabit(9999, updated_data, db_session)  # ID inexistente
    assert habit_response is None


def test_update_habit_record(db_session: Session):
    # Crear un hábito para asociar el registro
    habit_data = HabitCreate(
        name="Correr",
        description="Correr 5 km",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="🏃",
        booleanMetric=True,
        order=3,
    )
    habit = create_habit(db_session, habit_data)

    # Crear un registro de hábito
    record_data = HabitRecordCreate(
        habit_id=habit.id,
        date=date,
        completion=True,
    )
    record_response = create_habit_record(db_session, record_data)

    # Actualizar el registro de hábito
    updated_record_data = HabitRecordUpdate(
        date=date,
        completion=False,
    )
    updated_record_response = updateHabitRecord(
        record_response.id, updated_record_data, db_session
    )
    assert updated_record_response is not None
    assert updated_record_response.completion == updated_record_data.completion
    # Pasamos a utc
    updated_record_date_utc = updated_record_response.date.replace(tzinfo=timezone.utc)
    assert updated_record_date_utc == updated_record_data.date
    assert updated_record_response.habit_id == record_response.habit_id
    assert updated_record_response.id == record_response.id
    assert updated_record_response.completion == updated_record_data.completion


def test_update_habit_record_not_found(db_session: Session):
    # Intentar actualizar un registro de hábito que no existe
    updated_record_data = HabitRecordUpdate(
        date=date,
        completion=False,
    )
    updated_record_response = updateHabitRecord(
        9999, updated_record_data, db_session
    )  # ID inexistente
    assert updated_record_response is None


def test_delete_habit(db_session: Session):
    # Crear un hábito para eliminar
    habit_data = HabitCreate(
        name="Dormir",
        description="Dormir 8 horas",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="😴",
        booleanMetric=True,
        order=4,
    )
    habit = create_habit(db_session, habit_data)

    # Eliminar el hábito
    delete_response = deleteHabit(habit.id, db_session)
    assert delete_response
    # Buscamos en la bd
    deleted_habit = db_session.query(Habit).filter(Habit.id == habit.id).first()
    assert deleted_habit is None


def test_delete_habit_not_found(db_session: Session):
    # Intentar eliminar un hábito que no existe
    delete_response = deleteHabit(9999, db_session)  # ID inexistente
    assert not delete_response


def test_delete_habit_records(db_session: Session):
    # Crear un hábito para eliminar
    habit_data = HabitCreate(
        name="Beber agua",
        description="Beber 2 litros de agua",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="💧",
        booleanMetric=True,
        order=5,
    )
    habit = create_habit(db_session, habit_data)

    # Crear un registro de hábito asociado
    record_data = HabitRecordCreate(
        habit_id=habit.id,
        date=date,
        completion=True,
    )
    habit_record = create_habit_record(db_session, record_data)
    created_habit_record = (
        db_session.query(HabitRecord).filter(HabitRecord.id == habit_record.id).first()
    )
    assert created_habit_record is not None

    # Eliminar el registro
    delete_response = deleteHabitRecord(habit_record.id, db_session)
    assert delete_response
    # Buscamos en la bd
    deleted_habit_records = (
        db_session.query(HabitRecord).filter(HabitRecord.id == habit_record.id).first()
    )

    assert deleted_habit_records is None


def test_delete_habit_record_not_found(db_session: Session):
    # Intentar eliminar un registro de hábito que no existe
    delete_response = deleteHabitRecord(9999, db_session)  # ID inexistente
    assert not delete_response


def test_get_habit(db_session: Session):
    # Crear un hábito para obtener
    habit_data = HabitCreate(
        name="Escribir",
        description="Escribir un diario",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="📝",
        booleanMetric=True,
        order=6,
    )
    habit = create_habit(db_session, habit_data)

    # Obtener el hábito
    habit_response = getHabit(habit.id, db_session)
    assert habit_response is not None
    assert habit_response.name == habit_data.name
    assert habit_response.description == habit_data.description
    assert habit_response.frequency == habit_data.frequency
    assert habit_response.frequencyQuantity == habit_data.frequencyQuantity
    assert habit_response.presentation == habit_data.presentation
    assert habit_response.emoji == habit_data.emoji
    assert habit_response.booleanMetric == habit_data.booleanMetric


def test_get_habit_not_found(db_session: Session):
    # Intentar obtener un hábito que no existe
    habit_response = getHabit(9999, db_session)  # ID inexistente
    assert habit_response is None


def test_get_habit_records(db_session: Session):
    # Crear un hábito para obtener sus registros
    habit_data = HabitCreate(
        name="Cocinar",
        description="Cocinar una comida saludable",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="🍳",
        booleanMetric=True,
        order=7,
    )
    habit = create_habit(db_session, habit_data)

    # Crear un registro de hábito asociado
    record_data = HabitRecordCreate(
        habit_id=habit.id,
        date=date,
        completion=True,
    )
    habit_record = create_habit_record(db_session, record_data)

    # Obtener el hábito
    habit_record_response = getHabitRecord(habit_record.id, db_session)
    assert habit_record_response is not None
    assert habit_record_response.habit_id == record_data.habit_id
    # Pasamos a utc
    habit_response_date_utc = habit_record_response.date.replace(tzinfo=timezone.utc)
    assert habit_response_date_utc == record_data.date
    assert habit_record_response.completion == record_data.completion


def test_get_habit_record_not_found(db_session: Session):
    # Intentar obtener un registro de hábito que no existe
    habit_record_response = getHabitRecord(9999, db_session)  # ID inexistente
    assert habit_record_response is None


def test_list_habits(db_session: Session):
    # Crear varios hábitos para listar
    habit_data_1 = HabitCreate(
        name="Hábito 1",
        description="Descripción del hábito 1",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="🔹",
        booleanMetric=True,
        order=2,
    )
    habit_data_2 = HabitCreate(
        name="Hábito 2",
        description="Descripción del hábito 2",
        frequency=FrequencyEnum.weekly,
        frequencyQuantity=2,
        presentation=PresentationEnum.arriba,
        emoji="🔸",
        booleanMetric=False,
        order=1,
    )
    create_habit(db_session, habit_data_1)
    create_habit(db_session, habit_data_2)

    # Listar los hábitos
    habits_response = listHabits(0, 10, db_session)
    assert len(habits_response) >= 2  # Aseguramos que hay al menos los dos creados
    # Debemos asegurarnos de que los hábitos estén ordenados por el campo 'order'
    assert (
        habits_response[0].name == habit_data_2.name
    )  # El hábito con order=1 debe aparecer primero
    assert (
        habits_response[1].name == habit_data_1.name
    )  # El hábito con order=2 debe aparecer después


def test_list_habit_records(db_session: Session):
    # Crear un hábito para listar sus registros
    habit_data = HabitCreate(
        name="Hábito para listar registros",
        description="Descripción del hábito para listar registros",
        frequency=FrequencyEnum.daily,
        frequencyQuantity=1,
        presentation=PresentationEnum.abajo,
        emoji="📋",
        booleanMetric=True,
        order=3,
    )
    habit = create_habit(db_session, habit_data)

    # Crear varios registros de hábito asociados
    record_data_1 = HabitRecordCreate(
        habit_id=habit.id,
        date=date.replace(day=date.day + 1),  # Día siguiente
        completion=True,
    )
    record_data_2 = HabitRecordCreate(
        habit_id=habit.id,
        date=date,
        completion=False,
    )
    create_habit_record(db_session, record_data_1)
    create_habit_record(db_session, record_data_2)

    # Listar los registros del hábito
    habit_records_response = listHabitRecords(habit.id, 0, 10, db_session)
    assert (
        len(habit_records_response) >= 2
    )  # Aseguramos que hay al menos los dos creados
    # Deben estar ordenados por fecha descendente
    assert (
        habit_records_response[0].date.replace(tzinfo=timezone.utc)
        == record_data_1.date
    )  # El registro con la fecha más reciente debe aparecer primero
    assert (
        habit_records_response[1].date.replace(tzinfo=timezone.utc)
        == record_data_2.date
    )  # El registro con la fecha más antigua debe aparecer después
