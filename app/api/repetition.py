"""
CRUD repeticion de eventos.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import app.services.eventRepetitionService as eventRepetitionService
from app.api.event import ListEventsResponse
from app.core.database import get_db
from app.schemas import ListEventRepetitionsResponse

router = APIRouter(prefix="/repetitions", tags=["repetitions"])


@router.get(
    "/events",
    response_model=ListEventsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="list_events_by_repetition_id",
)
def get_events_by_repetition_id(
    repetition_id: int, skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> ListEventsResponse:
    """Lista los eventos asociados a una repetición específica, limit debe ser una valor mayor a 0"""
    if limit <= 0 or skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit debe ser un valor mayor a 0 y skip no puede ser negativo",
        )
    try:
        db_events = eventRepetitionService.getEventsByRepetitionId(
            repetition_id, skip, limit, db
        )
    except eventRepetitionService.RepetitionException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return ListEventsResponse(events=db_events, skip=skip, limit=limit)


@router.get(
    "/{date}",
    response_model=ListEventsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_events_happening_on_date",
)
def get_events_happening_on_date(
    date: str, db: Session = Depends(get_db)
) -> ListEventsResponse:
    """Lista los eventos que están ocurriendo en una fecha específica. La fecha debe ser en formato ISO 8601 (YYYY-MM-DD) solo requiere esos datos"""

    try:
        parsedDate = datetime.strptime(date, "%Y-%m-%d")
        db_events = eventRepetitionService.getTodayEvents(parsedDate, db)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de fecha inválido. Debe ser YYYY-MM-DD",
        )
    except eventRepetitionService.RepetitionException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return ListEventsResponse(events=db_events, skip=0, limit=len(db_events))


@router.get(
    "/",
    response_model=ListEventRepetitionsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="list_repetitions",
)
def list_repetitions(db: Session = Depends(get_db)) -> ListEventRepetitionsResponse:
    """Listas todas las opciones de repetición disponibles"""
    try:
        db_repetitions = eventRepetitionService.listRepetitions(db)
    except eventRepetitionService.RepetitionException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return ListEventRepetitionsResponse(
        repetitions=db_repetitions, skip=0, limit=len(db_repetitions)
    )
