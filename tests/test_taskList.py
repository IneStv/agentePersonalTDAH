print("\n=== Tests Task List ===")


from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.orm import Session
from app.models import TaskList, Event

from app.services.taskListService import TaskListCreate, TaskListUpdate, getTaskListById ,createTaskList, updateTaskList, deleteTaskList, listTaskLists


def create_sample_task_list(db_session: Session) -> TaskList:
    """Crea una lista de tareas de muestra para pruebas"""
    task_list = TaskList(name="Sample Task List", position=db_session.query(TaskList).count() + 1)
    db_session.add(task_list)
    db_session.commit()
    db_session.refresh(task_list)
    return task_list

@pytest.fixture(scope="function")
def create_sample_task_event_type(db_session: Session):
    from app.models.event import EffectEnum
    from app.services.eventTypeService import EventType
    """Crea un tipo de evento task de muestra para pruebas"""
    event_type : EventType = EventType(id=0,name="Sample Event Type", color="#FFFFFF", effect=EffectEnum.none)
    db_session.add(event_type)
    db_session.commit()
    db_session.refresh(event_type)
    return event_type

def create_sample_event(db_session: Session, task_list_id: int | None, type_id: int = 0, title: str = "Sample Event", end_time: datetime | None = None) -> Event:
    """Crea un evento de muestra para pruebas"""
    event = Event(title=title, type_id=type_id, task_list_id=task_list_id, end_time=end_time)
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


def test_create_task_list(db_session : Session):
    task_list_create = TaskListCreate(name="Test Task List", position=1)
    task_list_response = createTaskList(task_list_create, db_session)
    assert task_list_response.name == "Test Task List"
    assert task_list_response.position == 1


def test_get_task_list_by_id(db_session : Session):
    task_list = create_sample_task_list(db_session)
    #task_type = create_sample_task_event_type(db_session)
    create_sample_event(db_session, task_list.id, type_id=0, title="Task Event 1")
    create_sample_event(db_session, task_list.id, type_id=0, title="Task Event 2")
    task_list_response = getTaskListById(task_list.id, db_session)
    assert task_list_response is not None
    assert task_list_response.name == "Sample Task List"
    assert task_list_response.position == 1
    assert len(task_list_response.events) == 2
    assert any(event.title == "Task Event 1" for event in task_list_response.events)
    assert any(event.title == "Task Event 2" for event in task_list_response.events)


def test_update_task_list(db_session : Session):
    task_list = create_sample_task_list(db_session)
    task_list_update = TaskListUpdate(name="Updated Task List")
    updated_task_list_response = updateTaskList(task_list.id, task_list_update, db_session)
    assert updated_task_list_response is not None
    assert updated_task_list_response.name == "Updated Task List"
    assert updated_task_list_response.position == 1

def test_delete_task_list(db_session : Session):
    id_0_task_list = TaskList(name="Sin especificar", special=0, position=0, id=0)
    db_session.add(id_0_task_list)
    db_session.commit()
    task_list = create_sample_task_list(db_session)
    event = create_sample_event(db_session, task_list.id)
    delete_result = deleteTaskList(task_list.id, db_session)
    assert delete_result is True
    # Verificar que el evento se reasignó a la lista "Sin especificar" (ID 0)
    updated_event = db_session.query(Event).filter(Event.id == event.id).first()
    assert updated_event is not None
    assert updated_event.task_list_id == 0 or updated_event.task_list_id == None # Sin especificar es ambas


def test_list_task_lists(db_session : Session):
    task_list1 = create_sample_task_list(db_session)
    task_list2 = create_sample_task_list(db_session)
    task_lists = listTaskLists(0,10, db_session)
    assert len(task_lists.task_lists) == 2# Contiene TaskListResponse, no TaskList entonces comparamos por id
    assert task_list1.id in [tl.id for tl in task_lists.task_lists]
    assert task_list2.id in [tl.id for tl in task_lists.task_lists]

def test_delete_special_task_list(db_session : Session):
    special_task_list = TaskList(name="Hoy", special=1, position=1)
    db_session.add(special_task_list)
    db_session.commit()
    db_session.refresh(special_task_list)
    delete_result = deleteTaskList(special_task_list.id, db_session)
    assert delete_result is False

date : datetime = datetime.strptime("2026-01-01T10:00:00Z", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
# Es jueves 1 de enero de 2026 a las 10:00

def test_calculate_special_task_list(db_session : Session):
    from app.services.taskListService import calculateSpecialTaskList, createSpecialTaskLists
    createSpecialTaskLists(db_session) # Aseguramos que las listas especiales existen, si falla es por la conexion
    #Creamos tareas con diferentes fechas de vencimiento para probar el cálculo de las listas especiales
    today = date + timedelta(hours=2)# A las 12 
    this_week : datetime = today + timedelta(days=2)#Esta semana el sabado 3 de enero
    this_month : datetime = today + timedelta(days=21)#Este mes el 22 de enero
    next_month : datetime = today + timedelta(days=40)#No debería aparecer en ninguna lista especial, el 12 de febrero

    today_task = create_sample_event(db_session, task_list_id=None, title="Today Task", end_time=today)
    this_week_task = create_sample_event(db_session, task_list_id=None, title="This Week Task", end_time=this_week)
    this_month_task = create_sample_event(db_session, task_list_id=None, title="This Month Task", end_time=this_month)
    next_month_task = create_sample_event(db_session, task_list_id=None, title="Next Month Task", end_time=next_month)
    
    result = calculateSpecialTaskList(db_session, today)
    assert result is True

    # Verificar que las tareas se asignaron a las listas especiales correctas
    none_list = db_session.query(TaskList).filter(TaskList.special == 0).first()
    today_list = db_session.query(TaskList).filter(TaskList.special == 1).first()
    week_list = db_session.query(TaskList).filter(TaskList.special == 2).first()
    month_list = db_session.query(TaskList).filter(TaskList.special == 3).first()

    today_task_updated = db_session.query(Event).filter(Event.id == today_task.id).first()
    this_week_task_updated = db_session.query(Event).filter(Event.id == this_week_task.id).first()
    this_month_task_updated = db_session.query(Event).filter(Event.id == this_month_task.id).first()
    next_month_task_updated = db_session.query(Event).filter(Event.id == next_month_task.id).first()

    assert today_task_updated is not None
    assert today_list is not None
    assert today_task_updated.task_list_id == today_list.id

    assert this_week_task_updated is not None
    assert week_list is not None
    assert this_week_task_updated.task_list_id == week_list.id

    assert this_month_task_updated is not None
    assert month_list is not None
    assert this_month_task_updated.task_list_id == month_list.id

    assert next_month_task_updated is not None
    assert none_list is not None
    assert next_month_task_updated.task_list_id == none_list.id

# Tests faltantes:
# getTaskListsBySpecial