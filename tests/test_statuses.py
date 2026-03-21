print("\n=== Tests Estados ===")

from app.models.event import EventStatus


def test_event_status_crud(db_session):
    s1 = EventStatus(name="Open", position=1)
    s2 = EventStatus(name="Closed", position=2)
    db_session.add_all([s1, s2])
    db_session.commit()

    assert db_session.query(EventStatus).count() == 2

    fetched = db_session.query(EventStatus).filter_by(position=1).first()
    assert fetched is not None
    assert fetched.name == "Open"
