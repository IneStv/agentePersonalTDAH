from datetime import datetime, timedelta, timezone

import pytest

import app.services.eventRepetitionService as repetitionService
from app.schemas import EventCreate
from app.services.eventService import createEvent

print("=== Tests Repetition ===")

date = datetime.strptime("2026-01-01T10:00:00Z", "%Y-%m-%dT%H:%M:%SZ").replace(
    tzinfo=timezone.utc
)
# Es jueves 1 de enero de 2026 a las 10:00


@pytest.fixture(
    scope="function"
)  # Es llamado antes de ejecutar cualquier test en este módulo
def create_test_repetition(db_session):
    """Función auxiliar para crear una repetición de evento de prueba"""
    rep_in = repetitionService.createAllRepetitions(db_session)
    if not rep_in:
        raise Exception("No se pudo crear la repetición de evento de prueba")
    else:
        return True


def getDate() -> datetime:
    """Función auxiliar para obtener la fecha actual"""
    return date


def create_test_event(
    db_session, start: datetime, repetition_id: int, title: str = "Test Event"
):
    """Función auxiliar para crear un evento de prueba"""
    ev_in = EventCreate(
        title=title, description="desc", start_time=start, repetition_id=repetition_id
    )
    return createEvent(ev_in, db_session)


def test_get_yearly_events(db_session):
    """Prueba para obtener eventos anuales"""
    start_time = getDate() + timedelta(days=1)
    create_test_event(
        db_session, start_time, 4, "Test Evento anual"
    )  # Repetición anual
    create_test_event(
        db_session, start_time, 3, "Test Evento mensual"
    )  # Repetición mensual
    events = repetitionService.getEventsByRepetitionId(4, 0, 10, db_session)
    assert any(event.title == "Test Evento anual" for event in events), (
        "No se encontró el evento anual"
    )
    assert not any(event.title == "Test Evento mensual" for event in events), (
        "Se encontró un evento mensual en la lista de eventos anuales"
    )


def test_get_today_events(db_session):
    """Prueba para obtener eventos diarios"""
    start_time = getDate()  # Es jueves 1 de enero de 2026 a las 10:00
    diario = "Test Evento diario"
    semanal = "Test Evento semanal"
    entresemana = "Test Evento entresemana"
    mensual = "Test Evento mensual"
    anual = "Test Evento anual"
    create_test_event(db_session, start_time, 0, diario)  # Repetición diaria
    create_test_event(
        db_session, start_time, 1, entresemana
    )  # Repetición entresemana (de lunes a viernes)
    create_test_event(
        db_session, start_time, 2, semanal
    )  # Repetición semanal (un dia a la semana jueves)
    create_test_event(
        db_session, start_time, 3, mensual
    )  # Repetición mensual Cada mes el día 1
    create_test_event(
        db_session, start_time, 4, anual
    )  # Repetición anual Cada año el 1 de enero

    eventsFirst = repetitionService.getTodayEvents(
        start_time + timedelta(days=2), db_session
    )  # Sabado 3 de enero de 2026
    assert any(event.title == diario for event in eventsFirst), (
        "No se encontró el evento diario en la lista de eventos first"
    )
    assert not any(event.title == entresemana for event in eventsFirst), (
        "Se encontró un evento entresemana en la lista de eventos first"
    )
    assert not any(event.title == semanal for event in eventsFirst), (
        "Se encontró un evento semanal en la lista de eventos first"
    )
    assert not any(event.title == mensual for event in eventsFirst), (
        "Se encontró un evento mensual en la lista de eventos first"
    )
    assert not any(event.title == anual for event in eventsFirst), (
        "Se encontró un evento anual en la lista de eventos first"
    )

    eventsSecond = repetitionService.getTodayEvents(
        start_time + timedelta(days=6), db_session
    )  # Miercoles 7 de enero de 2026
    assert any(event.title == diario for event in eventsSecond), (
        "No se encontró el evento diario en la lista de eventos second"
    )
    assert any(event.title == entresemana for event in eventsSecond), (
        "No se encontró el evento entresemana en la lista de eventos second"
    )
    assert not any(event.title == semanal for event in eventsSecond), (
        "Se encontró el evento semanal en la lista de eventos second"
    )
    assert not any(event.title == mensual for event in eventsSecond), (
        "Se encontró un evento mensual en la lista de eventos second"
    )
    assert not any(event.title == anual for event in eventsSecond), (
        "Se encontró un evento anual en la lista de eventos second"
    )

    eventsThird = repetitionService.getTodayEvents(
        start_time + timedelta(days=31), db_session
    )  # Domingo 1 de febrero de 2026
    assert any(event.title == diario for event in eventsThird), (
        "No se encontró el evento diario en la lista de eventos third"
    )
    assert not any(event.title == entresemana for event in eventsThird), (
        "Se encontró un evento entresemana en la lista de eventos third"
    )
    assert not any(event.title == semanal for event in eventsThird), (
        "Se encontró un evento semanal en la lista de eventos third"
    )
    assert any(event.title == mensual for event in eventsThird), (
        "No se encontró el evento mensual en la lista de eventos third"
    )
    assert not any(event.title == anual for event in eventsThird), (
        "Se encontró un evento anual en la lista de eventos third"
    )

    eventsFourth = repetitionService.getTodayEvents(
        start_time + timedelta(days=365), db_session
    )  # Viernes 1 de enero de 2027
    assert any(event.title == diario for event in eventsFourth), (
        "No se encontró el evento diario en la lista de eventos fourth"
    )
    assert any(event.title == entresemana for event in eventsFourth), (
        "No se encontró el evento entresemana en la lista de eventos fourth"
    )
    assert not any(event.title == semanal for event in eventsFourth), (
        "Se encontró un evento semanal en la lista de eventos fourth"
    )
    assert any(event.title == mensual for event in eventsFourth), (
        "No se encontró un evento mensual en la lista de eventos fourth"
    )
    assert any(event.title == anual for event in eventsFourth), (
        "No se encontró el evento anual en la lista de eventos fourth"
    )


def test_create_all_repetitions_and_list(db_session):
    """Prueba para crear todas las repeticiones"""
    repetitions = repetitionService.createAllRepetitions(db_session)
    if not repetitions:
        raise Exception("No se pudieron crear las repeticiones de evento de prueba")
    from app.services.eventRepetitionService import DEFAULT_REPETITIONS

    listed = repetitionService.listRepetitions(db_session)
    assert len(listed) == 5, "No se listaron todas las repeticiones"
    assert any(rep.name == DEFAULT_REPETITIONS[0] for rep in listed), (
        "No se encontró la repetición " + DEFAULT_REPETITIONS[0]
    )
    assert any(rep.name == DEFAULT_REPETITIONS[1] for rep in listed), (
        "No se encontró la repetición " + DEFAULT_REPETITIONS[1]
    )
    assert any(rep.name == DEFAULT_REPETITIONS[2] for rep in listed), (
        "No se encontró la repetición " + DEFAULT_REPETITIONS[2]
    )
    assert any(rep.name == DEFAULT_REPETITIONS[3] for rep in listed), (
        "No se encontró la repetición " + DEFAULT_REPETITIONS[3]
    )
    assert any(rep.name == DEFAULT_REPETITIONS[4] for rep in listed), (
        "No se encontró la repetición " + DEFAULT_REPETITIONS[4]
    )
