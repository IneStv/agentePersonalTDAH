# app/services/taskListService.py - Servicios para la gestión de listas de tareas
from datetime import datetime

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.event import Event, TaskList
from app.schemas import (
    ListTaskListsResponse,
    TaskListCompleteResponse,
    TaskListCreate,
    TaskListResponse,
    TaskListUpdate,
)


class TaskListException(Exception):
    """Excepción personalizada para errores relacionados con listas de tareas"""

    pass


SPECIAL_TASK_LISTS = {0: "Sin especificar", 1: "Hoy", 2: "Esta semana", 3: "Este mes"}

TASK_BASE_QUERY = Event.type_id == 0


def createSpecialTaskLists(db: Session):
    """Crea las listas de tareas especiales (Sin especificar, Hoy, Esta semana, Este mes) si no existen y devuelve sus IDs"""
    sin_especificar_id = None
    hoy_id = None
    semana_id = None
    mes_id = None
    try:
        position = db.query(TaskList).count()
        for special_id, name in SPECIAL_TASK_LISTS.items():
            existing_list = (
                db.query(TaskList).filter(TaskList.special == special_id).first()
            )
            if existing_list is None:
                position += 1
                makeSafePosition(db, position)
                db_task_list = TaskList(
                    name=name, special=special_id, position=position
                )
                db.add(db_task_list)
                existing_list = db_task_list
            if special_id == 0:
                sin_especificar_id = existing_list.id
            elif special_id == 1:
                hoy_id = existing_list.id
            elif special_id == 2:
                semana_id = existing_list.id
            elif special_id == 3:
                mes_id = existing_list.id
        db.commit()
    except Exception as e:
        db.rollback()
        raise TaskListException(
            f"Error al crear las listas de tareas especiales: {str(e)}"
        )
    return (sin_especificar_id, hoy_id, semana_id, mes_id)


def makeSafePosition(db: Session, position: int) -> int:
    """Asegura que la posición dada es válida dentro del rango de listas de tareas existentes"""
    position_valid = db.query(TaskList).filter(TaskList.position == position).first()
    if position_valid:
        # Obtenemos todas las posiciones
        max_pos = db.query(func.max(TaskList.position)).scalar()
        return (max_pos or 0) + 1
    return position


def listTaskLists(skip: int, limit: int, db: Session) -> ListTaskListsResponse:
    """Lista todas las listas de tareas dentro del rango"""
    if skip < 0 or limit <= 0:
        raise TaskListException("Los parámetros de paginación no son válidos.")

    task_lists = (
        db.query(TaskList)
        .order_by(TaskList.position.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    task_lists = [
        TaskListResponse.model_validate(task_list) for task_list in task_lists
    ]
    return ListTaskListsResponse(task_lists=task_lists, skip=skip, limit=limit)


def createTaskList(task_list_create: TaskListCreate, db: Session) -> TaskListResponse:
    """Crea una nueva lista de tareas"""
    if not task_list_create.position:
        task_list_create.position = db.query(TaskList).count() + 1
    db_task_list = TaskList(
        name=task_list_create.name, position=task_list_create.position
    )
    db.add(db_task_list)
    db.commit()
    db.refresh(db_task_list)
    return TaskListResponse.model_validate(db_task_list)


def updateTaskList(
    task_list_id: int, task_list_update: TaskListUpdate, db: Session
) -> TaskListResponse | None:
    """Actualiza una lista de tareas existente"""
    db_task_list = db.query(TaskList).filter(TaskList.id == task_list_id).first()
    if not db_task_list:
        return None
    if task_list_update.name is not None:
        db_task_list.name = task_list_update.name
    db.commit()
    db.refresh(db_task_list)
    return TaskListResponse.model_validate(db_task_list)


def deleteTaskList(task_list_id: int, db: Session) -> bool:
    """Elimina una lista de tareas por su ID"""
    db_task_list = db.query(TaskList).filter(TaskList.id == task_list_id).first()
    if not db_task_list:
        return False
    if db_task_list.special is not None:
        return False  # No se pueden eliminar las listas especiales, buena suerte al cliente
    if db_task_list.events:
        # Reasignar tareas a la lista "Sin especificar" antes de eliminar la lista
        # Primero obtenemos la id de la lista "Sin especificar"
        default_list = db.query(TaskList).filter(TaskList.special == 0).first()
        if not default_list:
            createSpecialTaskLists(db)  # Forzamos la creacion (AUTO-REPAIR)
            default_list = db.query(TaskList).filter(TaskList.special == 0).first()
            if not default_list:
                raise TaskListException(
                    "No se pudo crear la lista de tareas 'Sin especificar'."
                )  # Esto no debería pasar, pero por si acaso
        db.query(Event).filter(TASK_BASE_QUERY).filter(
            Event.task_list_id == db_task_list.id
        ).update({Event.task_list_id: default_list.id}, synchronize_session=False)
    db.delete(db_task_list)
    db.commit()
    return True


def calculateSpecialTaskList(
    db: Session, newToday: datetime = datetime.now()
) -> bool | TaskListException:
    """Calcula las listas de tareas especiales (Hoy, Esta semana, Este mes)"""
    try:
        # Primero obtenmos la id de las listas especiales
        sin_especificar_list = db.query(TaskList).filter(TaskList.special == 0).first()
        hoy_list = db.query(TaskList).filter(TaskList.special == 1).first()
        semana_list = db.query(TaskList).filter(TaskList.special == 2).first()
        mes_list = db.query(TaskList).filter(TaskList.special == 3).first()

        if not sin_especificar_list or not hoy_list or not semana_list or not mes_list:
            createSpecialTaskLists(db)  # Forzamos la creacion (AUTO-REPAIR)
            sin_especificar_list = (
                db.query(TaskList).filter(TaskList.special == 0).first()
            )
            hoy_list = db.query(TaskList).filter(TaskList.special == 1).first()
            semana_list = db.query(TaskList).filter(TaskList.special == 2).first()
            mes_list = db.query(TaskList).filter(TaskList.special == 3).first()
            if (
                not sin_especificar_list
                or not hoy_list
                or not semana_list
                or not mes_list
            ):
                raise TaskListException(
                    "No se pudo crear la listas de tareas especiales."
                )  # Esto no debería pasar, pero por si acaso

        # Segundo se eliminan las tareas de las listas especiales para recalcular, deben tener fecha de fin ya que se basa en eso
        none_tasks = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.end_time != None)
            .filter(Event.task_list_id.is_(None))
            .update(
                {Event.task_list_id: sin_especificar_list.id}, synchronize_session=False
            )
        )
        reasigned_tasks = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.end_time != None)
            .filter(
                or_(
                    Event.task_list_id == hoy_list.id,
                    Event.task_list_id == semana_list.id,
                    Event.task_list_id == mes_list.id,
                )
            )
            .filter(Event.task_list_id.is_(None))
            .update(
                {Event.task_list_id: sin_especificar_list.id}, synchronize_session=False
            )
        )
        # Primero inicio y fin de cada periodo
        import calendar
        from datetime import timedelta

        today = newToday.date()
        # El dias a las 00:00:00
        today_start = today - timedelta(
            hours=newToday.hour,
            minutes=newToday.minute,
            seconds=newToday.second,
            microseconds=newToday.microsecond,
        )
        # El dia a las 23:59:59
        today_end = today_start + timedelta(days=1) - timedelta(seconds=1)

        # Ese lunes a las 00:00:00 y domingo a las 23:59:59 de la semana actual
        week_start = today_start - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=7) - timedelta(seconds=1)

        # Ese mes desde el día 1 a las 00:00:00 hasta el último día a las 23:59:59
        month_start = today_start.replace(day=1)
        last_day = calendar.monthrange(today.year, today.month)[1]
        month_end = today_end.replace(day=last_day)

        # Luego se asignan las tareas a cada lista especial
        base_query = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.task_list_id == sin_especificar_list.id)
        )
        base_cout = base_query.count()
        # print(f"Calculando listas especiales para {base_cout} tareas sin especificar, se han reasignado {reasigned_tasks + none_tasks} tareas a 'Sin especificar' para recalcular.")
        daily_list_count = base_query.filter(
            Event.end_time >= today_start, Event.end_time <= today_end
        ).update({Event.task_list_id: hoy_list.id})
        weekly_list_count = base_query.filter(
            Event.end_time >= week_start, Event.end_time <= week_end
        ).update({Event.task_list_id: semana_list.id})
        monthly_list_count = base_query.filter(
            Event.end_time >= month_start, Event.end_time <= month_end
        ).update({Event.task_list_id: mes_list.id})
        # print(f"Reasignadas {daily_list_count} tareas a 'Hoy', {weekly_list_count} tareas a 'Esta semana' y {monthly_list_count} tareas a 'Este mes'.")
        db.commit()
    except Exception as e:
        db.rollback()
        raise TaskListException(
            f"Error al calcular las listas de tareas especiales: {str(e)}"
        )
        # return False
    return True


def getTaskListById(task_list_id: int, db: Session) -> TaskListCompleteResponse | None:
    """Obtiene una lista de tareas por su ID"""
    task_list = db.query(TaskList).filter(TaskList.id == task_list_id).first()
    if not task_list:
        return None
    if (
        task_list.special
    ):  # Si es una lista especial recalcularmos todas las listas especiales
        calculateSpecialTaskList(db)
    task_list = (
        db.query(TaskList).filter(TaskList.id == task_list_id).first()
    )  # Volvemos a obtener la lista actualizada
    if not task_list:  # Para que no me de warnings
        return None
    if task_list.special == 0:  # Sin especificar
        task_list.events = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.task_list_id == task_list.id or Event.task_list_id == None)
            .all()
        )
    else:
        task_list.events = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.task_list_id == task_list.id)
            .all()
        )
    return TaskListCompleteResponse.model_validate(task_list)


def getTaskListBySpecial(
    special: int, date: datetime, db: Session
) -> TaskListCompleteResponse | None:
    """Obtiene una lista de tareas por su tipo especial (0: Sin especificar, 1: Hoy, 2: Esta semana, 3: Este mes)"""
    calculateSpecialTaskList(
        db, date
    )  # Recalculamos las listas especiales antes de obtenerlas, por si acaso
    task_list = db.query(TaskList).filter(TaskList.special == special).first()
    if not task_list:
        return None
    if task_list.special == 0:  # Sin especificar
        task_list.events = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.task_list_id == task_list.id or Event.task_list_id == None)
            .all()
        )
    else:
        task_list.events = (
            db.query(Event)
            .filter(TASK_BASE_QUERY)
            .filter(Event.task_list_id == task_list.id)
            .all()
        )
    return TaskListCompleteResponse.model_validate(task_list)
