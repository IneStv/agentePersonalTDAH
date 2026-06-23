from datetime import datetime, time

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.models.event import Event, Repetition
from app.schemas import EventRepetitionResponse, EventResponse


class RepetitionException(Exception):
    """Excepción personalizada para errores relacionados con repeticiones"""

    pass


DEFAULT_REPETITIONS = {
    0: "Diaria",
    1: "Diaria sin fin de semana",
    2: "Semanal",
    3: "Mensual",
    4: "Anual",
}  # No moficar sin cuidado, eventos y repeticiones depende de estas ids


def getEventsByRepetitionId(
    repetition_id: int, skip: int, limit: int, db: Session
) -> list[EventResponse]:
    """Obtiene todos los eventos asociados a una repetición específica"""

    db_events = (
        db.query(Event)
        .filter_by(repetition_id=repetition_id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [EventResponse.model_validate(event) for event in db_events]


def createAllRepetitions(db: Session) -> bool:
    """Crea las repticiones por defecto en la base de datos si no existen"""
    try:
        for repetition_id, repetition_name in DEFAULT_REPETITIONS.items():
            if not db.query(Repetition).filter_by(name=repetition_name).first():
                db.add(Repetition(id=repetition_id, name=repetition_name))
        db.commit()
    except Exception:
        db.rollback()
        return False

    return True


def calculateExtraRepetition(
    start_time: datetime, repetition_id: int | None
) -> str | None:
    """Calcula la información adicional de la repetición para eventos semanales, mensuales y anuales"""
    if not repetition_id:
        return None
    if not start_time:
        return None
    if repetition_id not in DEFAULT_REPETITIONS or repetition_id in [0, 1]:
        return None

    elif repetition_id == 2:
        return str(start_time.weekday())
    elif repetition_id == 3:
        return str(start_time.day)
    elif repetition_id == 4:
        return start_time.strftime("%d/%m")


def getTodayEvents(today: datetime, db: Session) -> list[EventResponse]:
    """Obtiene todos los eventos que se repiten hoy"""

    events = []
    # Obtener todas las repeticiones sencillas
    end_of_day = datetime.combine(today.date(), time.max)
    base_query = (
        db.query(Event)
        .filter(Event.repetition_id.is_not(None))
        .filter(Event.start_time <= end_of_day)
        .filter((Event.end_time.is_(None)) | (Event.end_time >= today))
    )

    reps = [0]
    if today.weekday() < 5:  # Si es un día de entre-semana
        reps.append(1)

    # Si repetition_id es semanal(2) filtrar por el día de la semana, si es mensual(3) por el día del mes, si es anual(4) por el día y mes
    weekday_condition = calculateExtraRepetition(today, 2)
    monthday_condition = calculateExtraRepetition(today, 3)
    yearday_condition = calculateExtraRepetition(today, 4)

    cond_daily = Event.repetition_id.in_(reps)
    cond_weekly = and_(
        Event.repetition_id == 2, Event.extraRepeticion == weekday_condition
    )
    cond_monthly = and_(
        Event.repetition_id == 3, Event.extraRepeticion == monthday_condition
    )
    cond_yearly = and_(
        Event.repetition_id == 4, Event.extraRepeticion == yearday_condition
    )

    events = base_query.filter(
        or_(cond_daily, cond_weekly, cond_monthly, cond_yearly)
    ).all()

    return [EventResponse.model_validate(event) for event in events]


def listRepetitions(db: Session) -> list[EventRepetitionResponse]:
    """Lista las repeticiones de eventos"""
    db_repetitions = db.query(Repetition).all()
    return [
        EventRepetitionResponse.model_validate(repetition)
        for repetition in db_repetitions
    ]
