from datetime import datetime

from app.models.event import Repetition, Event
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.services.eventService import EventResponse


class EventRepetitionResponse(BaseModel):
    id: int
    name: str
    
    model_config = ConfigDict(
        from_attributes=True)

class RepetitionException(Exception):
    """Excepción personalizada para errores relacionados con repeticiones"""
    pass


DEFAULT_REPETITIONS = {
    0: "Diaria",
    1: "Diaria sin fin de semana",
    2: "Semanal",
    3: "Mensual",
    4: "Anual",
} # No moficar sin cuidado, eventos y repeticiones depende de estas ids

def getEventsByRepetitionId(repetition_id: int, db : Session) -> list[Event]:
    """Obtiene todos los eventos asociados a una repetición específica"""
    return db.query(Event).filter(Event.repetition_id == repetition_id).all()

def createAllRepetitions(db : Session) -> bool:
    """Crea las repticiones por defecto en la base de datos si no existen"""
    try:
        for repetition_id, repetition_name in DEFAULT_REPETITIONS.items():
            if not db.query(Repetition).filter_by(name=repetition_name).first():
                db.add(Repetition(id=repetition_id, name=repetition_name))
        db.commit()
    except Exception as e:
        db.rollback()
        return False
    
    return True

def calculateExtraRepetition(start_time : datetime,repetition_id: int | None) -> str | None:
    """Calcula la información adicional de la repetición para eventos semanales, mensuales y anuales"""
    if not repetition_id:
        return None
    if not start_time:
        return None
    if repetition_id not in DEFAULT_REPETITIONS or repetition_id in [0,1]:
        return None
    
    elif repetition_id == 2:
        return str(start_time.weekday())
    elif repetition_id == 3:            
        return str(start_time.day)
    elif repetition_id == 4:        
        return start_time.strftime("%d/%m")


def getTodayEvents(db : Session) -> list[EventResponse]:
    """Obtiene todos los eventos que se repiten hoy"""
    today = datetime.now().date()
    events = []
    # Obtener todas las repeticiones
    base_query = db.query(Event).filter(Event.repetition_id != None).filter(Event.start_time <= today).filter((Event.end_time == None) | (Event.end_time >= today))
    reps = [0]
    if today.weekday() < 5:  # Si es un día de semana
        reps.append(1)
    events = base_query.filter(Event.repetition_id.in_(reps)).all()

    # Si repetition_id es semanal(2) filtrar por el día de la semana, si es mensual(3) por el día del mes, si es anual(4) por el día y mes 
    other_events = base_query.filter(Event.repetition_id.in_([2,3,4])).all()
    for event in other_events:#Habria que filtar en la BD pero bueno, con una cache que se recalcule cada día o al modificar/crear eventos estara bien
        if event.repetition_id == 2 and event.extraRepeticion == str(today.weekday()):
            events.append(event)
        elif event.repetition_id == 3 and event.extraRepeticion == str(today.day):
            events.append(event)
        elif event.repetition_id == 4 and event.extraRepeticion == today.strftime("%d/%m"):
            events.append(event)

    eventsResponse = []
    for event in events:
        eventsResponse.append(EventResponse.model_validate(event))
    return eventsResponse