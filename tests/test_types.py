from app.services.eventTypeService import (
    EventTypeCreate,
    EventTypeUpdate,
    createEventType,
    deleteEventType,
    getAllEventTypes,
    getEventTypeById,
    updateEventType,
)

print("=== Tests Types ===")


def create_test_event_type(db_session, name="Test Type"):
    """Función auxiliar para crear un tipo de evento de prueba"""
    et_in = EventTypeCreate(name=name)
    return createEventType(et_in, db_session)


def test_create_event_type(db_session):
    # Crear
    et_in = EventTypeCreate(name="Test Type")
    et_out = createEventType(et_in, db_session)
    assert et_out.id is not None
    assert et_out.name == "Test Type"


def test_get_event_type(db_session):
    et_out = create_test_event_type(db_session)
    # Obtener
    fetched = getEventTypeById(et_out.id, db_session)
    assert fetched is not None
    assert fetched.name == "Test Type"


def test_update_event_type(db_session):
    et_out = create_test_event_type(db_session)
    # Actualizar
    et_update = EventTypeUpdate(name="Updated Type")
    updated = updateEventType(et_out.id, et_update, db_session)
    assert updated is not None
    assert updated.name == "Updated Type"


def test_list_event_types(db_session):
    # Crear varios tipos de evento
    create_test_event_type(db_session)
    create_test_event_type(db_session)
    # Listar
    types = getAllEventTypes(db_session)
    assert len(types) >= 2


def test_delete_event_type(db_session):
    et_out = create_test_event_type(db_session)
    # Eliminar
    deleteEventType(et_out.id, db_session)
    # Verificar eliminación
    deleted = getEventTypeById(et_out.id, db_session)
    assert deleted is None
