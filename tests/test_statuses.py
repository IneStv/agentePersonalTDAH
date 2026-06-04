from app.models.event import EventStatus
from app.services.eventStatusService import (
    EventStatusCreate,
    EventStatusUpdate,
    createEventStatus,
    deleteEventStatus,
    getAllEventStatuses,
    getEventStatusById,
    updateEventStatus,
)

print("=== Tests Estados ===")


def create_test_event_status(db_session, name="Test Status"):
    """Función auxiliar para crear un estado de evento de prueba"""
    es_in = EventStatusCreate(name=name)
    return createEventStatus(es_in, db_session)


def test_create_event_status(db_session):
    # Crear
    es_in = EventStatusCreate(name="Test Status")
    es_out = createEventStatus(es_in, db_session)
    assert es_out.id is not None
    assert es_out.name == "Test Status"


def test_get_event_status(db_session):
    es_out = create_test_event_status(db_session)
    # Obtener
    fetched = getEventStatusById(es_out.id, db_session)
    assert fetched is not None
    assert fetched.name == "Test Status"


def test_update_event_status(db_session):
    es_out = create_test_event_status(db_session)
    # Actualizar
    es_update = EventStatusUpdate(name="Updated Status")
    updated = updateEventStatus(es_out.id, es_update, db_session)
    assert updated is not None
    assert updated.name == "Updated Status"


def test_list_event_statuses(db_session):
    # Crear varios estados de evento
    create_test_event_status(db_session)
    create_test_event_status(db_session)
    # Listar
    statuses = getAllEventStatuses(db_session)
    assert len(statuses) >= 2


def test_delete_event_status(db_session):
    es_out = create_test_event_status(db_session)
    # Eliminar
    response = deleteEventStatus(es_out.id, db_session)
    assert response is True
    assert (
        db_session.query(EventStatus).filter(EventStatus.id == es_out.id).first()
        is None
    )
