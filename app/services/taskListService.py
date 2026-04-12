from app.models.event import TaskList, Event
from app.schemas import EventResponse, TaskListCompleteResponse, TaskListCreate, TaskListUpdate, TaskListResponse, ListTaskListsResponse
from sqlalchemy.orm import Session

class TaskListException(Exception):
    """Excepción personalizada para errores relacionados con listas de tareas"""
    pass

SPECIAL_TASK_LISTS = {
    0: "Sin especificar",
    1: "Hoy",
    2: "Esta semana",
    3: "Este mes"
}

TASK_BASE_QUERY = Event.type_id == 0

def listTaskLists(skip: int, limit: int, db : Session) -> ListTaskListsResponse:
    """Lista todas las listas de tareas dentro del rango"""
    if skip < 0 or limit <= 0:
        raise TaskListException("Los parámetros de paginación no son válidos.")
    
    task_lists = db.query(TaskList).offset(skip).limit(limit).all()
    task_lists = [TaskListResponse.model_validate(task_list) for task_list in task_lists]
    return ListTaskListsResponse(task_lists=task_lists, skip=skip, limit=limit)

def createTaskList(task_list_create: TaskListCreate, db: Session) -> TaskListResponse:
    """Crea una nueva lista de tareas"""
    if not task_list_create.position:
        task_list_create.position = db.query(TaskList).count() + 1
    db_task_list = TaskList(name=task_list_create.name, position=task_list_create.position)
    db.add(db_task_list)
    db.commit()
    db.refresh(db_task_list)
    return TaskListResponse.model_validate(db_task_list)

def updateTaskList(task_list_id: int, task_list_update: TaskListUpdate, db: Session) -> TaskListResponse | None:
    """Actualiza una lista de tareas existente"""
    db_task_list = db.query(TaskList).filter(TaskList.id == task_list_id).first()
    if not db_task_list:
        return None
    if task_list_update.name is not None:
        db_task_list.name = task_list_update.name
    db.commit()
    db.refresh(db_task_list)
    return TaskListResponse.model_validate(db_task_list)

def deleteTaskList(task_list_id: int, db: Session) -> bool | TaskListException:
    """Elimina una lista de tareas por su ID"""
    db_task_list = db.query(TaskList).filter(TaskList.id == task_list_id).first()
    if not db_task_list:
        return False
    if db_task_list.special is not None:
        raise TaskListException("No se puede eliminar una lista de tareas especial.")
    if db_task_list.tasks:
        # Reasignar tareas a la lista "Sin especificar" (ID 0) antes de eliminar la lista
        db.query(Event).filter(TASK_BASE_QUERY).filter(TaskList.id == db_task_list.id).update({Event.task_list_id: 0})
    db.delete(db_task_list)
    db.commit()
    return True

def calculateSpecialTaskList(db: Session) -> bool | TaskListException: 
    """Calcula las listas de tareas especiales (Hoy, Esta semana, Este mes)"""
    try:
        #Primero se eliminan las tareas de las listas especiales para recalcular
        db.query(Event).filter(TASK_BASE_QUERY).filter(Event.task_list_id.in_(SPECIAL_TASK_LISTS.keys())).update({Event.task_list_id: 0})
        # Primero inicio y fin de cada periodo
        import calendar
        from datetime import datetime, timedelta

        today = datetime.now().date()

        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        month_start = today.replace(day=1)
        last_day = calendar.monthrange(today.year, today.month)[1]
        month_end = today.replace(day=last_day)

        # Luego se asignan las tareas a cada lista especial
        base_query = db.query(Event).filter(TASK_BASE_QUERY).filter(Event.task_list_id == 0)
        daily_list_count = base_query.filter(Event.end_time == today).update({Event.task_list_id: 1})
        weekly_list_count = base_query.filter(Event.end_time >= week_start, Event.end_time <= week_end).update({Event.task_list_id: 2})
        monthly_list_count = base_query.filter(Event.end_time >= month_start, Event.end_time <= month_end).update({Event.task_list_id: 3})
        db.commit()
    except Exception as e:
        db.rollback()
        raise TaskListException(f"Error al calcular las listas de tareas especiales: {str(e)}")
        #return False
    return True

def getTaskListById(task_list_id: int, db: Session) -> TaskListCompleteResponse | None:
    """Obtiene una lista de tareas por su ID"""
    task_list = db.query(TaskList).filter(TaskList.id == task_list_id).first()
    if not task_list:
        return None
    # Obtener las tareas asociadas a esta lista
    #tasks = task_list.tasks
    # Asignar las tareas a la respuesta
    #task_list.tasks = [EventResponse.model_validate(task) for task in tasks]
    return TaskListCompleteResponse.model_validate(task_list)