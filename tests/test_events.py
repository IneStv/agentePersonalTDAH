print("\n=== Tests Eventos ===")

from datetime import datetime, timezone, timedelta

from app.services.eventService import (
    createEvent,
    getEvent,
    updateEvent,
    deleteEvent,
    EventCreate,
)


def test_create_get_update_delete_event(db_session):
    start = datetime.now(timezone.utc) + timedelta(days=1)

    # Crear
    ev_in = EventCreate(title="Test Event", description="desc", start_time=start)
    ev_out = createEvent(ev_in, db_session)
    assert ev_out.id is not None
    assert ev_out.title == "Test Event"

    # Obtener
    fetched = getEvent(ev_out.id, db_session)
    assert fetched is not None
    assert fetched.title == "Test Event"

    # Actualizar
    ev_update = EventCreate(title="Updated Title", start_time=start)
    updated = updateEvent(ev_out.id, ev_update, db_session)
    assert updated.title == "Updated Title"

    # Eliminar
    assert deleteEvent(ev_out.id, db_session) is True
    assert getEvent(ev_out.id, db_session) is None
