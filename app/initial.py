import app.models as models
from app.core.database import Base, engine
from app.services.eventRepetitionService import createAllRepetitions
from app.services.taskListService import createSpecialTaskLists


def initialize_database():
    """Función para inicializar la base de datos (crear tablas) y datos por defecto"""
    Base.metadata.create_all(bind=engine)
    # Insertar datos por defecto si no existen, (ya que se pueden modificar se deberia en el futuro una tabla de configuración)
    default_statuses = [
        {"name": "Pendiente", "position": 0},
        {"name": "En Proceso", "position": 1},
        {"name": "Realizado", "position": 2},
        {"name": "No realizado", "position": 3},
    ]
    default_types = [
        {"name": "Tarea", "color": "#ff00ff", "effect": "none", "id": 0},
        {"name": "Personal", "color": "#ff0000", "effect": "none", "id": 1},
        {"name": "Trabajo", "color": "#00ff00", "effect": "none", "id": 2},
        {"name": "Salud", "color": "#0000ff", "effect": "none", "id": 3},
        {"name": "Ocio", "color": "#ffff00", "effect": "none", "id": 4},
    ]
    # Cambiar a usar servicios para insertar datos por defecto
    from sqlalchemy.orm import Session

    db = Session(bind=engine)
    print(
        "Insertando estados por defecto..."
    )  # Se hace por id, y asi se pueden modificar
    for status in default_statuses:
        if (
            not db.query(models.EventStatus)
            .filter(models.EventStatus.position == status["position"])
            .first()
        ):
            db.add(models.EventStatus(**status))
    print("Insertando tipos por defecto...")
    for etype in default_types:
        if (
            not db.query(models.EventType)
            .filter(models.EventType.id == etype["id"])
            .first()
        ):
            db.add(models.EventType(**etype))
    db.commit()

    print("Insertando repeticiones por defecto...")
    if not createAllRepetitions(db):
        print("Error al crear repeticiones por defecto.")
    else:
        print("Repeticiones correctas.")
    try:
        createSpecialTaskLists(db)  # Crear listas de tareas especiales por defecto
        print("Listas de tareas especiales creadas correctamente.")
    except Exception as e:
        print(f"Error al crear listas de tareas especiales: {str(e)}")

    return
