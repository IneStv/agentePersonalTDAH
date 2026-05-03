print("\n=== Tests Eventos ===")

from datetime import datetime, timezone, timedelta

from app.services.eventService import (
    createEvent,
    getEvent,
    updateEvent,
    deleteEvent,
    EventCreate,
    EventUpdate
)

def create_test_event(db_session):
    """Función auxiliar para crear un evento de prueba"""
    start = datetime.now(timezone.utc) + timedelta(days=1)
    ev_in = EventCreate(title="Test Event", description="desc", start_time=start)
    return createEvent(ev_in, db_session)


def test_create_event(db_session):
    start = datetime.now(timezone.utc) + timedelta(days=1)
    # Crear
    ev_in = EventCreate(title="Test Event", description="desc", start_time=start)
    ev_out = createEvent(ev_in, db_session)
    assert ev_out.id is not None
    assert ev_out.title == "Test Event"

def test_get_event(db_session):
    ev_out = create_test_event(db_session)
    # Obtener
    fetched = getEvent(ev_out.id, db_session)
    assert fetched is not None
    assert fetched.title == "Test Event"


def test_update_event(db_session):
    ev_out = create_test_event(db_session)
    # Actualizar
    ev_update = EventUpdate(title="Updated Title", start_time=ev_out.start_time)
    updated = updateEvent(ev_out.id, ev_update, db_session)
    assert updated is not None
    assert updated.title == "Updated Title"


def test_delete_event(db_session):
    ev_out = create_test_event(db_session)
    # Eliminar
    assert deleteEvent(ev_out.id, db_session) is True
    assert getEvent(ev_out.id, db_session) is None


# Tests faltantes:
# List events