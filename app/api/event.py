"""
CRUD  de eventos
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

import app.services.eventService as eventService
from app.core.database import get_db

router = APIRouter(prefix="/events", tags=["events"])


class ListEventsResponse(BaseModel):
    events: list[eventService.EventResponse]
    skip: int
    limit: int


@router.post(
    "/",
    response_model=eventService.EventResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_event",
)
def create_event(
    event: eventService.EventCreate, db: Session = Depends(get_db)
) -> eventService.EventResponse:
    """
    Crea un nuevo evento, los subtipos, estados y repeticiones deben existir previamente, debe tener fecha de inicio.
    El formato de la fecha debe ser ISO 8601, por ejemplo: "2024-01-01T10:00:00Z"
    Representa un suceso con inicio y final definido que se quiere registrar en el calendario
    Repeticion del evento indica si el evento se repite en el tiempo, para que deje de repetirse se debe marcar la fecha de fin
    Unicamente los eventos de tipo 0 (tarea) pueden tener una lista de tareas asociada
    """
    db_event = eventService.createEvent(
        event, db
    )  # Hay que gestionar la comprobación de que los subtipos, estados y repeticiones existen previamente
    return db_event


@router.get(
    "/{event_id}",
    response_model=eventService.EventResponse,
    operation_id="read_event_by_id",
)
def read_event(
    event_id: int, db: Session = Depends(get_db)
) -> eventService.EventResponse:
    """Obtiene un evento por su ID"""
    db_event = eventService.getEvent(event_id, db)
    if db_event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event not found"
        )
    return db_event


@router.put(
    "/{event_id}",
    status_code=status.HTTP_200_OK,
    response_model=eventService.EventResponse,
    operation_id="update_event_by_id",
)
def update_event(
    event_id: int, event: eventService.EventUpdate, db: Session = Depends(get_db)
) -> eventService.EventResponse:
    """Actualiza un evento por su ID"""
    db_event = eventService.updateEvent(event_id, event, db)
    if db_event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event not found"
        )
    return db_event


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_event_by_id",
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Elimina un evento por su ID"""
    deleted = eventService.deleteEvent(event_id, db)
    if deleted is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event not found"
        )
    else:
        return {"detail": "Event deleted successfully"}


@router.get(
    "/",
    response_model=ListEventsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="list_events_with_pagination",
)
def list_events(
    skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> ListEventsResponse:
    """Lista todos los eventos, limit debe ser una valor mayor a 0"""
    try:
        db_events = eventService.listEvents(skip, limit, db)
    except eventService.EventException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    if db_events is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No events found"
        )
    else:
        return ListEventsResponse(events=db_events, skip=skip, limit=limit)
