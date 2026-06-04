"""
CRUD de estados de eventos
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

import app.services.eventStatusService as eventStatusService
from app.core.database import get_db


class ListEventStatusesResponse(BaseModel):
    event_statuses: list[eventStatusService.EventStatusResponse]


router = APIRouter(prefix="/event-status", tags=["event-status"])


@router.post(
    "/",
    response_model=eventStatusService.EventStatusResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_event_status",
)
def create_event_status(
    event_status: eventStatusService.EventStatusCreate, db: Session = Depends(get_db)
) -> eventStatusService.EventStatusResponse:
    """Crea un nuevo estado de evento"""
    db_event_status = eventStatusService.createEventStatus(event_status, db)
    return db_event_status


@router.get(
    "/{event_status_id}",
    response_model=eventStatusService.EventStatusResponse,
    operation_id="read_event_status_by_id",
)
def read_event_status(
    event_status_id: int, db: Session = Depends(get_db)
) -> eventStatusService.EventStatusResponse:
    """Obtiene un estado de evento por su ID"""
    db_event_status = eventStatusService.getEventStatusById(event_status_id, db)
    if db_event_status is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event status not found"
        )
    return db_event_status


@router.get(
    "/", response_model=ListEventStatusesResponse, operation_id="list_event_statuses"
)
def list_event_statuses(db: Session = Depends(get_db)) -> ListEventStatusesResponse:
    """Lista todos los estados de eventos"""
    db_event_statuses = eventStatusService.getAllEventStatuses(db)
    return ListEventStatusesResponse(
        event_statuses=[
            eventStatusService.EventStatusResponse.model_validate(event_status)
            for event_status in db_event_statuses
        ]
    )


@router.put(
    "/{event_status_id}",
    status_code=status.HTTP_200_OK,
    response_model=eventStatusService.EventStatusResponse,
    operation_id="update_event_status",
)
def update_event_status(
    event_status_id: int,
    event_status_update: eventStatusService.EventStatusUpdate,
    db: Session = Depends(get_db),
) -> eventStatusService.EventStatusResponse:
    """Actualiza un estado de evento existente"""
    db_event_status = eventStatusService.updateEventStatus(
        event_status_id, event_status_update, db
    )
    if db_event_status is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event status not found"
        )
    return db_event_status


@router.delete(
    "/{event_status_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_event_status",
)
def delete_event_status(event_status_id: int, db: Session = Depends(get_db)):
    """Elimina un estado de evento por su ID"""
    deleted = eventStatusService.deleteEventStatus(event_status_id, db)
    if deleted is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Event status not found"
        )
    else:
        return {"detail": "Event status deleted successfully"}
