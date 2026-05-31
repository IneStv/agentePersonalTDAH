from datetime import datetime, timedelta

import pytest
from sqlalchemy.orm import Session

from app.models import Event, TaskList
from app.services.taskListService import (
    TaskListCreate,
    TaskListUpdate,
    createTaskList,
    deleteTaskList,
    getTaskListById,
    getTaskListBySpecial,
    listTaskLists,
    updateTaskList,
)

print("=== Tests Task List ===")


def create_sample_task_list(db_session: Session) -> TaskList:
    """Crea una lista de tareas de muestra para pruebas"""
    task_list = TaskList(
        name="Sample Task List", position=db_session.query(TaskList).count() + 1
    )
    db_session.add(task_list)
    db_session.commit()
    db_session.refresh(task_list)
    return task_list


@pytest.fixture(scope="function")
def create_sample_task_event_type(db_session: Session):
    from app.models.event import EffectEnum
    from app.services.eventTypeService import EventType

    """Crea un tipo de evento task de muestra para pruebas"""
    event_type: EventType = EventType(
        id=0, name="Sample Event Type", color="#FFFFFF", effect=EffectEnum.none
    )
    db_session.add(event_type)
    db_session.commit()
    db_session.refresh(event_type)
    return event_type


def create_sample_event(
    db_session: Session,
    task_list_id: int | None,
    type_id: int = 0,
    title: str = "Sample Event",
    end_time: datetime | None = None,
) -> Event:
    """Crea un evento de muestra para pruebas"""
    event = Event(
        title=title, type_id=type_id, task_list_id=task_list_id, end_time=end_time
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


def test_create_task_list(db_session: Session):
    task_list_create = TaskListCreate(name="Test Task List", position=1)
    task_list_response = createTaskList(task_list_create, db_session)
    assert task_list_response.name == "Test Task List"
    assert task_list_response.position == 1


def test_get_task_list_by_id(db_session: Session):
    task_list = create_sample_task_list(db_session)
    # task_type = create_sample_task_event_type(db_session)
    create_sample_event(db_session, task_list.id, type_id=0, title="Task Event 1")
    create_sample_event(db_session, task_list.id, type_id=0, title="Task Event 2")
    task_list_response = getTaskListById(task_list.id, db_session)
    assert task_list_response is not None
    assert task_list_response.name == "Sample Task List"
    assert task_list_response.position == 1
    assert len(task_list_response.events) == 2
    assert any(event.title == "Task Event 1" for event in task_list_response.events)
    assert any(event.title == "Task Event 2" for event in task_list_response.events)


def test_update_task_list(db_session: Session):
    task_list = create_sample_task_list(db_session)
    task_list_update = TaskListUpdate(name="Updated Task List")
    updated_task_list_response = updateTaskList(
        task_list.id, task_list_update, db_session
    )
    assert updated_task_list_response is not None
    assert updated_task_list_response.name == "Updated Task List"
    assert updated_task_list_response.position == 1


def test_delete_task_list(db_session: Session):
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
    assert (
        updated_event.task_list_id == 0 or updated_event.task_list_id is None
    )  # Sin especificar es ambas


def test_list_task_lists(db_session: Session):
    task_list1 = create_sample_task_list(db_session)
    task_list2 = create_sample_task_list(db_session)
    task_lists = listTaskLists(0, 10, db_session)
    assert (
        len(task_lists.task_lists) == 2
    )  # Contiene TaskListResponse, no TaskList entonces comparamos por id
    assert task_list1.id in [tl.id for tl in task_lists.task_lists]
    assert task_list2.id in [tl.id for tl in task_lists.task_lists]


def test_delete_special_task_list(db_session: Session):
    special_task_list = TaskList(name="Hoy", special=1, position=1)
    db_session.add(special_task_list)
    db_session.commit()
    db_session.refresh(special_task_list)
    delete_result = deleteTaskList(special_task_list.id, db_session)
    assert delete_result is False


# Es jueves 1 de enero de 2026 a las 10:00
date: datetime = datetime.strptime("2026-01-01T10:00:00Z", "%Y-%m-%dT%H:%M:%SZ")


def test_calculate_special_task_list(db_session: Session):
    from app.services.taskListService import (
        calculateSpecialTaskList,
        createSpecialTaskLists,
    )

    createSpecialTaskLists(
        db_session
    )  # Aseguramos que las listas especiales existen, si falla es por la conexion
    # Creamos tareas con diferentes fechas de vencimiento para probar el cálculo de las listas especiales
    today = date + timedelta(hours=2)  # A las 12
    this_week: datetime = today + timedelta(days=2)  # Esta semana el sabado 3 de enero
    this_month: datetime = today + timedelta(days=21)  # Este mes el 22 de enero
    next_month: datetime = today + timedelta(
        days=40
    )  # No debería aparecer en ninguna lista especial, el 12 de febrero

    today_task = create_sample_event(
        db_session, task_list_id=None, title="Today Task", end_time=today
    )
    this_week_task = create_sample_event(
        db_session, task_list_id=None, title="This Week Task", end_time=this_week
    )
    this_month_task = create_sample_event(
        db_session, task_list_id=None, title="This Month Task", end_time=this_month
    )
    next_month_task = create_sample_event(
        db_session, task_list_id=None, title="Next Month Task", end_time=next_month
    )

    result = calculateSpecialTaskList(db_session, today)
    assert result is True

    # Verificar que las tareas se asignaron a las listas especiales correctas
    none_list = db_session.query(TaskList).filter(TaskList.special == 0).first()
    today_list = db_session.query(TaskList).filter(TaskList.special == 1).first()
    week_list = db_session.query(TaskList).filter(TaskList.special == 2).first()
    month_list = db_session.query(TaskList).filter(TaskList.special == 3).first()

    today_task_updated = (
        db_session.query(Event).filter(Event.id == today_task.id).first()
    )
    this_week_task_updated = (
        db_session.query(Event).filter(Event.id == this_week_task.id).first()
    )
    this_month_task_updated = (
        db_session.query(Event).filter(Event.id == this_month_task.id).first()
    )
    next_month_task_updated = (
        db_session.query(Event).filter(Event.id == next_month_task.id).first()
    )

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


def test_get_task_lists_by_special(db_session: Session):
    from app.services.taskListService import SPECIAL_TASK_LISTS

    todayTaskTitle = "Special Task Today"
    todayTaskDate = date + timedelta(hours=2)  # Hoy a las 12
    create_sample_event(  # Lista hoy
        db_session,
        task_list_id=None,
        title=todayTaskTitle,
        end_time=todayTaskDate,
    )
    thisWeekTitle = "Special Task This Week"
    thisWeekDate = date + timedelta(days=2)  # Sabado 3 de enero de 2026
    create_sample_event(  # Lista esta semana
        db_session,
        task_list_id=None,
        title=thisWeekTitle,
        end_time=thisWeekDate,
    )
    thisMonthTitle = "Special Task This Month"
    thisMonthDate = date + timedelta(days=21)  # Jueves 22 de enero de 2026
    create_sample_event(  # Lista este mes
        db_session,
        task_list_id=None,
        title=thisMonthTitle,
        end_time=thisMonthDate,
    )
    create_sample_event(  # No debería aparecer en ninguna lista especial, el 12 de febrero de 2026
        db_session,
        task_list_id=None,
        title="Special Task Next Month",
        end_time=date + timedelta(days=40),
    )

    # Aseguramos que las listas especiales existen, si falla es por la conexion
    special_task_lists = getTaskListBySpecial(1, date, db_session)
    # Obtener la lista especial "Hoy"
    assert special_task_lists is not None
    special_today = special_task_lists.events
    assert len(special_today) == 1
    assert special_task_lists.name == SPECIAL_TASK_LISTS[1]
    assert special_today[0].title == todayTaskTitle
    assert special_today[0].end_time == todayTaskDate

    special_task_lists = getTaskListBySpecial(2, date, db_session)
    # Obtener la lista especial "Esta semana"
    assert special_task_lists is not None
    special_week = special_task_lists.events
    assert len(special_week) == 1
    assert special_task_lists.name == SPECIAL_TASK_LISTS[2]
    assert special_week[0].title == thisWeekTitle
    assert special_week[0].end_time == thisWeekDate

    special_task_lists = getTaskListBySpecial(3, date, db_session)
    # Obtener la lista especial "Este mes"
    assert special_task_lists is not None
    special_month = special_task_lists.events
    assert len(special_month) == 1
    assert special_task_lists.name == SPECIAL_TASK_LISTS[3]
    assert special_month[0].title == thisMonthTitle
    assert special_month[0].end_time == thisMonthDate
