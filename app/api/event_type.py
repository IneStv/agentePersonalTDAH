"""
CRUD de tipos de eventos
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

import app.services.eventTypeService as eventTypeService
from app.core.database import get_db


class ListEventTypesResponse(BaseModel):
    event_types: list[eventTypeService.EventTypeResponse]


router = APIRouter(prefix="/event-type", tags=["event-type"])


@router.post(
    "/",
    response_model=eventTypeService.EventTypeResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_event_type",
)
def create_event_type(
    event_type: eventTypeService.EventTypeCreate, db: Session = Depends(get_db)
) -> eventTypeService.EventTypeResponse:
    """Crea un nuevo tipo de evento"""
    db_event_type = eventTypeService.createEventType(event_type, db)
    return db_event_type


@router.get(
    "/{event_type_id}",
    response_model=eventTypeService.EventTypeResponse,
    status_code=status.HTTP_200_OK,
    operation_id="read_event_type_by_id",
)
def read_event_type(
    event_type_id: int, db: Session = Depends(get_db)
) -> eventTypeService.EventTypeResponse:
    """Obtiene un tipo de evento por su ID"""
    db_event_type = eventTypeService.getEventTypeById(event_type_id, db)
    if db_event_type is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event type not found"
        )
    return db_event_type


@router.get(
    "/",
    response_model=ListEventTypesResponse,
    status_code=status.HTTP_200_OK,
    operation_id="list_event_types",
)
def list_event_types(db: Session = Depends(get_db)) -> ListEventTypesResponse:
    """Obtiene una lista de todos los tipos de eventos"""
    event_types = eventTypeService.getAllEventTypes(db)
    return ListEventTypesResponse(event_types=event_types)


@router.put(
    "/{event_type_id}",
    response_model=eventTypeService.EventTypeResponse,
    status_code=status.HTTP_200_OK,
    operation_id="update_event_type",
)
def update_event_type(
    event_type_id: int,
    event_type: eventTypeService.EventTypeUpdate,
    db: Session = Depends(get_db),
) -> eventTypeService.EventTypeResponse:
    """Actualiza un tipo de evento existente"""
    db_event_type = eventTypeService.updateEventType(event_type_id, event_type, db)
    if db_event_type is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event type not found"
        )
    return db_event_type


@router.delete(
    "/{event_type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_event_type",
)
def delete_event_type(event_type_id: int, db: Session = Depends(get_db)) -> None:
    """Elimina un tipo de evento por su ID"""
    success = eventTypeService.deleteEventType(event_type_id, db)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event type not found"
        )
    return None
