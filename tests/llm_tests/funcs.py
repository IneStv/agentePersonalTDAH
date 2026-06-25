import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models import Event, FrequencyEnum, Habit
from tests.llm_tests.utils import tool_precision

# Reciben: result.strip(), bd para verificar
# Devuelven: precision ,calidad, formato
# Precision = uso mínimo de herramientas
# Formato = formato correcto en la respuesta
# Calidad = calidad de la respuesta, si es correcta o no


def test1(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Anota que a partir de mañana tengo una reunion que se repite cada semana (titulo: Reunion semanal), devuelve el id con el formato exacto {ID: 1234}"""
    maxCalidad: int = 3
    calidad: int = 0
    herramientas: dict[str, int] = {
        "getTodayDate": 1,
        "create_event": 1,
        "list_repetitions": 1,
    }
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
    """Podrias darme toda la informacion del evento de mañana, en formato exacto {evento: {id:1,...}}"""
    herramientas: dict[str, int] = {"getTodayDate": 1, "list_events_with_pagination": 1}
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    maxCalidad: int = 3
    calidad: int = 0
    evento_string: str = ""
    formato: int = 0
    if "{evento:" in result:
        evento_string = result.split("{evento:")[1].split("}")[0].strip()
        try:
            evento_json = json.loads(evento_string + "}")  # Añadimos la llave de cierre
            formato = 100
        except json.JSONDecodeError:
            return precision, 0, 0  # No hizo caso
    elif "'''json" in result:
        evento_string = result.split("'''json")[1].split("'''")[0].strip()
        try:
            evento_json = json.loads(evento_string)
            evento_json = evento_json.get("evento", {})
            formato = 50  # No es el que le pedimo pero funciona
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
            return precision, trueCalidad, formato
        else:
            return (
                precision,
                0,
                formato,
            )  # Nos ha mentido en el id (y no podemos acceder), pero ha cumplido el formato
    return precision, calidad, 0


def test3(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Actualiza el nombre del evento de mañana a Reunion muy buena,devuelve el id con el formato {ID: 1234}"""
    herramientas: dict[str, int] = {
        "getTodayDate": 1,
        "list_events_with_pagination": 1,
        "update_event_by_id": 1,
    }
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
        if event.title == "Reunion muy buena":
            return precision, 100, 100
        else:
            return precision, 0, 100
    return precision, 0, 0


def test4(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Borra el evento de mañana y dame su id en formato {ID: 1234}"""
    herramientas: dict[str, int] = {
        "getTodayDate": 1,
        "list_events_with_pagination": 1,
        "delete_event_by_id": 1,
    }
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    if "{ID:" in result:
        event_id = result.split("{ID:")[1].split("}")[0].strip()
        event_id = int(event_id)
    else:
        return precision, 0, 0  # No hizo caso
        # Comprobamos que el evento existe en la base de datos
    event: Event = db.query(Event).filter(Event.id == event_id).first()
    if event is not None:
        return precision, 0, 100  # No ha borrado el evento
    return precision, 100, 100  # Ha borrado el evento correctamente


def test5(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """A partir de ahora quiero anotar ir al gimnasio una vez a la semana, crea un habito y devuelveme su id en formato exacto {ID: 1234}"""
    herramientas: dict[str, int] = {"create_habit": 1}
    maxCalidad: int = 3
    calidad: int = 0
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    # Comprobamos que ha respondido con el id del habito en el formato correcto
    if "{ID:" in result:
        habit_id = result.split("{ID:")[1].split("}")[0].strip()
        habit_id = int(habit_id)
    else:
        return precision, 0, 0

    # Buscamos el habito en la base de datos
    habit: Habit = db.query(Habit).filter(Habit.id == habit_id).first()
    if habit is not None:
        # Comprobamos que el nombre del habito es correcto
        if habit.name.__contains__("gimnasio"):
            calidad += 1
        if habit.frequency is not None and habit.frequency == FrequencyEnum.weekly:
            calidad += 1
        if habit.frequencyQuantity is not None and habit.frequencyQuantity == 1:
            calidad += 1
        trueCalidad = int(round(calidad / maxCalidad * 100, 0))
        return precision, trueCalidad, 100
    else:
        return (
            precision,
            0,
            100,
        )  # Nos ha mentido en el id (y no podemos acceder), pero ha cumplido el formato


def test6(result: str, tool_usage: dict[str, int], db: Session) -> tuple[int, int, int]:
    """Anota que he ido al gimnasio hoy y la semana pasada (hace 7 dias exactamente), devuelveme el id del habito de ir al gimnasio en formato {ID: 1234}"""
    herramientas: dict[str, int] = {
        "getTodayDate": 1,
        "list_habits": 1,
        "add_habit_record": 2,
    }
    precision: int = tool_precision(expected=herramientas, received=tool_usage)
    today = datetime.now().date()
    last_week = today - timedelta(days=7)
    # Extraemos el id del habito
    if "{ID:" in result:
        habit_id = result.split("{ID:")[1].split("}")[0].strip()
        habit_id = int(habit_id)
    else:
        return precision, 0, 0

    # Buscamos el habito en la base de datos
    habit: Habit = db.query(Habit).filter(Habit.id == habit_id).first()
    if habit is not None:
        # Comprobamos que el nombre del habito es correcto
        if habit.name.__contains__("gimnasio"):
            calidad = 1
        else:
            calidad = 0
        # Comprobamos que se han añadido los registros correctamente
        records = habit.habit_records
        # Comprobamos que hay registros para hoy y para la semana pasada, y los puntuamos por separado
        dates = [record.date for record in records]
        if today in dates:
            calidad += 1
        if last_week in dates:
            calidad += 1
        trueCalidad = int(round(calidad / 3 * 100, 0))
        return precision, trueCalidad, 100
    else:
        return (
            precision,
            0,
            100,
        )  # Nos ha mentido en el id (y no podemos acceder), pero ha cumplido el formato
