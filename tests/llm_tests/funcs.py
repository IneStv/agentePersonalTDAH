import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.event import Event
from tests.llm_tests.utils import tool_precision

# Reciben: result.strip(), bd para verificar
# Devuelven: precision ,calidad, formato
# Precision = uso mínimo de herramientas
# Formato = formato correcto en la respuesta
# Calidad = calidad de la respuesta, si es correcta o no


def test1(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Anota que a partir de mañana tengo una reunion semanal (Nombre: Reunion semanal), devuelve el id con el formato {ID: 1234}"""
    maxCalidad: int = 3
    calidad: int = 0
    herramientas: dict[str, int] = {"getTodayDate": 1, "create_event": 1}
    precision: int = tool_precision(expected=herramientas, received=tool_usage)

    # Comprobamos que ha respondido con el id del evento en el formato correcto
    # Buscamos {ID:
    if "{ID:" in result:
        event_id = result.split("{ID:")[1].split("}")[0].strip()
        event_id = int(event_id)
    else:
        return precision, 0, 0  # No hizo caso
    # Comprobamos que el evento existe en la base de datos
    event: Event = db.query(Event).filter(Event.id == event_id).first()
    if event is not None:
        # Comprobamos que el nombre del evento es correcto
        if event.title == "Reunion semanal":
            calidad += 1
        if event.repetition is not None and event.repetition.name == "Semanal":
            calidad += 1
        # Comparamos la fecha
        if event.start_time is not None:
            tomorrow = datetime.now() + timedelta(days=1)
            if event.start_time.date() == tomorrow.date():
                calidad += 1
        trueCalidad = int(round(calidad / maxCalidad * 100, 0))
        return precision, trueCalidad, 100
    else:
        return (
            precision,
            0,
            100,
        )  # Nos ha mentido en el id (y no podemos acceder), pero ha cumplido el formato


def test2(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Podrias darme toda la informacion del evento de mañana, en formato json {"evento": {"id":1,...}}"""
    herramientas: dict[str, int] = {"getTodayDate": 1, "list_events_with_pagination": 1}
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    maxCalidad: int = 3
    calidad: int = 0
    if "{evento:" in result:
        evento_string: str = result.split("{evento:")[1].split("}")[0].strip()
        try:
            evento_json = json.loads(evento_string + "}")  # Añadimos la llave de cierre
        except json.JSONDecodeError:
            return precision, 0, 0  # No hizo caso

        # Comprobamos que existe y que ha mostrado los datos correctos
        event_id = int(evento_json.get("id"))
        event: Event = db.query(Event).filter(Event.id == event_id).first()
        # Ahora comparamos nombres y demas
        event_title = evento_json.get("title")
        event_start_time = evento_json.get("start_time")
        if event is not None:
            if event.title == event_title:
                calidad += 1
            if str(event.start_time) == event_start_time:
                calidad += 1
            if (
                event.repetition is not None
                and event.repetition.name == evento_json.get("repetition")
            ):
                calidad += 1
            trueCalidad = int(round(calidad / maxCalidad * 100, 0))
            return precision, trueCalidad, 100
        else:
            return (
                precision,
                0,
                100,
            )  # Nos ha mentido en el id (y no podemos acceder), pero ha cumplido el formato
    return precision, calidad, 0


def test3(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Actualiza el nombre del evento de mañana a Reunion muy buena"""
    herramientas: dict[str, int] = {
        "getTodayDate": 1,
        "list_events_with_pagination": 1,
        "update_event_by_id": 1,
    }
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    return precision, 0, 0


def test4(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Borra el ultimo evento que te mencione"""
    herramientas: dict[str, int] = {
        "getTodayDate": 1,
        "list_events_with_pagination": 1,
        "delete_event_by_id": 1,
    }
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    return precision, 0, 0
