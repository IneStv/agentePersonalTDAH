from sqlalchemy.orm import Session

from app.models.event import Event

# Reciben: result.strip(), bd para verificar
# Devuelven: precision ,calidad, formato


def test1(result: str, db: Session) -> tuple[int, int, int]:
    """Anota que a partir de mañana tengo una reunion semanal (Nombre: Reunion semanal), devuelve el id con el formato {ID: 1234}"""
    # Comprobamos que ha respondido con el id del evento en el formato correcto
    # Buscamos {ID:
    maxPrecision: int = 5
    maxCalidad: int = 5
    maxFormato: int = 5
    precision: int = 0
    calidad: int = 0
    formato: int = (
        0  # Se suma uno cada vez que cumple y al devolverlo se compara con el max
    )
    if "{ID:" in result:
        event_id = result.split("{ID:")[1].split("}")[0].strip()
    else:
        return 0, 0, 0  # No hizo caso
    # Comprobamos que el evento existe en la base de datos
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is not None:
        # Comprobamos que el nombre del evento es correcto
        if event.name == "Reunion semanal":
            return 100, 100, 100
        else:
            return 50, 50, 50
    else:
        return 0, 0, 0  # Nos ha mentido en el id


def test2(result, db) -> tuple[int, int, int]:
    """Podrias darme toda la informacion del evento anterior"""
    print(result)  # Prueba rapida
    return 0, 0, 0


def test3(result, db) -> tuple[int, int, int]:
    """Actualiza el nombre del ultimo evento a Reunion muy buena"""
    print(result)  # Prueba rapida
    return 0, 0, 0


def test4(result, db) -> tuple[int, int, int]:
    """Borra el ultimo evento que te mencione"""
    print(result)  # Prueba rapida
    return 0, 0, 0
