# app/services/eventService.py - Servicio para manejar eventos en la aplicación
from sqlalchemy.orm import Session

from app.models.event import Event, TaskList
from app.schemas import EventCreate, EventResponse, EventUpdate
from app.services.eventRepetitionService import calculateExtraRepetition


class EventException(Exception):
    """Excepción personalizada para errores relacionados con eventos"""

    pass


def validateEvent(event: EventCreate | EventUpdate):
    """Valida los datos de un evento antes de crear o actualizar"""
    if (
        not event.start_time or not event.end_time
    ):  # Habria que obtener el original y comprar
        return

    if event.end_time and event.end_time < event.start_time:
        raise EventException(
            "La fecha de finalización no puede ser anterior a la fecha de inicio."
        )


def createEvent(EventCreate: EventCreate, db: Session) -> EventResponse:
    """Crea un nuevo evento, los subtipos, estados y repeticiones deben existir previamente"""
    validateEvent(EventCreate)
    extra_repetition = calculateExtraRepetition(
        EventCreate.start_time, EventCreate.repetition_id
    )
    if EventCreate.type_id == 0 and EventCreate.task_list_id is None:
        task_list = db.query(TaskList).filter(TaskList.special == 0).first()
        if task_list:
            EventCreate.task_list_id = task_list.id
        else:
            raise EventException(
                "No se encontró una lista de tareas predeterminada para tareas sin lista."
            )

    db_event = Event(
        title=EventCreate.title,
        description=EventCreate.description,
        start_time=EventCreate.start_time,
        end_time=EventCreate.end_time,
        type_id=EventCreate.type_id,
        public=EventCreate.public,
        show_in_tasks=EventCreate.show_in_tasks,
        color=EventCreate.color,
        important=EventCreate.important,
        status_id=EventCreate.status_id,
        notification=EventCreate.notification,
        repetition_id=EventCreate.repetition_id,
        extraRepeticion=extra_repetition,
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return EventResponse.model_validate(db_event)


def getEvent(event_id: int, db: Session) -> EventResponse | None:
    """Obtiene un evento por su ID"""
    db_event = (
        db.query(Event)
        .filter(Event.id == event_id, Event.start_time.is_not(None))
        .first()
    )
    if db_event is None:
        return None
    return EventResponse.model_validate(db_event)


def updateEvent(
    event_id: int, event_data: EventUpdate, db: Session
) -> EventResponse | None:
    """Actualiza un evento por su ID"""
    validateEvent(event_data)
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        return None
    for key, value in event_data.model_dump(exclude_unset=True).items():
        setattr(db_event, key, value)

    # Recalcular la información adicional de la repetición si se ha modificado la fecha de inicio o la repetición
    if event_data.start_time or event_data.repetition_id:
        start_time = (
            event_data.start_time if event_data.start_time else db_event.start_time
        )
        repetition_id = (
            event_data.repetition_id
            if event_data.repetition_id
            else db_event.repetition_id
        )
        if start_time and repetition_id:
            db_event.extraRepeticion = calculateExtraRepetition(
                start_time, repetition_id
            )

    db.commit()
    db.refresh(db_event)
    return EventResponse.model_validate(db_event)


def deleteEvent(event_id: int, db: Session) -> bool:
    """Elimina un evento por su ID"""
    db_event = db.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        return False
    db.delete(db_event)
    db.commit()
    return True


def listEvents(skip: int, limit: int, db: Session) -> list[EventResponse]:
    """Lista todos los eventos dentro del rango"""
    if skip < 0 or limit <= 0:
        raise EventException("Los parámetros de paginación no son válidos.")
    db_events = (
        db.query(Event)
        .filter(Event.start_time.is_not(None))
        .order_by(Event.id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [EventResponse.model_validate(event) for event in db_events]
