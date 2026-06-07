# app/services/habitsService.py - Lógica de negocio para los hábitos
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import Habit, HabitRecord
from app.schemas import (
    HabitCreate,
    HabitRecordCreate,
    HabitRecordResponse,
    HabitRecordUpdate,
    HabitResponse,
    HabitUpdate,
)


class HabitsException(Exception):
    """Excepción personalizada para errores relacionados con los hábitos."""

    pass


# region Create


def createHabit(habit: HabitCreate, db: Session) -> HabitResponse:
    """Crea un nuevo hábito en la base de datos."""
    if habit.order is None:
        # Si se especifica un orden, se asigna el siguiente número disponible
        max_order = db.query(Habit).order_by(Habit.order.desc()).first()
        habit.order = (max_order.order + 1) if max_order else 0
    else:
        # Comprobamos que existe
        exists = db.query(Habit).filter(Habit.order == habit.order).first()
        if exists:
            raise HabitsException("El orden especificado ya existe")
    db_habit = Habit(
        name=habit.name,
        description=habit.description,
        frequency=habit.frequency,
        frequencyQuantity=habit.frequencyQuantity,
        presentation=habit.presentation,
        emoji=habit.emoji,
        booleanMetric=habit.booleanMetric,
        order=habit.order,
    )
    db.add(db_habit)
    db.commit()
    db.refresh(db_habit)
    return HabitResponse.model_validate(db_habit)


def createHabitRecord(record: HabitRecordCreate, db: Session) -> HabitRecordResponse:
    """Crea un nuevo registro de hábito en la base de datos."""
    if record.date is None:
        record.date = datetime.now(timezone.utc)
    else:
        if record.date.tzinfo is None:
            record.date = record.date.replace(tzinfo=timezone.utc)
        elif record.date.tzinfo != timezone.utc:
            record.date = record.date.astimezone(timezone.utc)

    db_record = HabitRecord(
        habit_id=record.habit_id,
        date=record.date,
        completion=record.completion,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return HabitRecordResponse.model_validate(db_record)


# region Read


def listHabits(skip: int, limit: int, db: Session) -> list[HabitResponse]:
    """Obtiene una lista de hábitos desde la base de datos."""
    db_habits = db.query(Habit).order_by(Habit.order).offset(skip).limit(limit).all()
    return [HabitResponse.model_validate(h) for h in db_habits]


def listHabitRecords(
    habitId: int, skip: int, limit: int, db: Session
) -> list[HabitRecordResponse]:
    """Obtiene una lista de registros de un hábito específico desde la base de datos."""
    db_records = (
        db.query(HabitRecord)
        .filter(HabitRecord.habit_id == habitId)
        .order_by(HabitRecord.date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [HabitRecordResponse.model_validate(r) for r in db_records]


def getHabit(id: int, db: Session) -> HabitResponse | None:
    """Obtiene un hábito específico desde la base de datos."""
    db_habit = db.query(Habit).filter(Habit.id == id).first()
    if not db_habit:
        return None
    return HabitResponse.model_validate(db_habit)


def getHabitRecord(id: int, db: Session) -> HabitRecordResponse | None:
    """Obtiene un registro de hábito específico desde la base de datos."""
    db_record = db.query(HabitRecord).filter(HabitRecord.id == id).first()
    if not db_record:
        return None
    return HabitRecordResponse.model_validate(db_record)


# region Update


def updateHabit(id: int, habit: HabitUpdate, db: Session) -> HabitResponse:
    """Actualiza un hábito específico en la base de datos."""
    db_habit = db.query(Habit).filter(Habit.id == id).first()
    if not db_habit:
        raise HabitsException("Hábito no encontrado")
    for field, value in habit.model_dump(exclude_unset=True).items():
        setattr(db_habit, field, value)
    db.commit()
    db.refresh(db_habit)
    return HabitResponse.model_validate(db_habit)


def updateHabitRecord(
    id: int, record: HabitRecordUpdate, db: Session
) -> HabitRecordResponse:
    """Actualiza un registro de hábito específico en la base de datos."""
    db_record = db.query(HabitRecord).filter(HabitRecord.id == id).first()
    if not db_record:
        raise HabitsException("Registro de hábito no encontrado")
    for field, value in record.model_dump(exclude_unset=True).items():
        setattr(db_record, field, value)
    db.commit()
    db.refresh(db_record)
    return HabitRecordResponse.model_validate(db_record)


# region Delete


def deleteHabit(id: int, db: Session) -> bool:
    """Elimina un hábito específico de la base de datos."""
    db_habit = db.query(Habit).filter(Habit.id == id).first()
    if not db_habit:
        return False
    try:
        db.delete(db_habit)
        db.commit()
    except Exception:
        db.rollback()
        return False
    return True


def deleteHabitRecord(id: int, db: Session) -> bool:
    """Elimina un registro de hábito específico de la base de datos."""
    db_record = db.query(HabitRecord).filter(HabitRecord.id == id).first()
    if not db_record:
        return False
    try:
        db.delete(db_record)
        db.commit()
    except Exception:
        db.rollback()
        return False
    return True
