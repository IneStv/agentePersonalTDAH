from datetime import datetime, timedelta, timezone

from app.models import Event, Habit, Metrics, User, UserSession


def test_user_can_have_multiple_sessions(db_session):
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="hashed-password",
    )
    user.sessions.extend(
        [
            UserSession(
                token_hash="a" * 64,
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            ),
            UserSession(
                token_hash="b" * 64,
                expires_at=datetime.now(timezone.utc) + timedelta(hours=2),
            ),
        ]
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert len(user.sessions) == 2
    assert all(session.user_id == user.id for session in user.sessions)
    assert user.username == "testuser"


def test_events_habits_and_metrics_can_belong_to_a_user(db_session):
    user = User(email="owner@example.com", password_hash="hashed-password")
    event = Event(title="Owned event", user=user)
    habit = Habit(name="Owned habit", order=1, user=user)
    metric = Metrics(name="Owned metric", user=user)

    db_session.add_all([user, event, habit, metric])
    db_session.commit()

    assert event.user_id == user.id
    assert habit.user_id == user.id
    assert metric.user_id == user.id


def test_existing_records_can_remain_without_a_user(db_session):
    event = Event(title="Existing event")
    habit = Habit(name="Existing habit", order=1)
    metric = Metrics(name="Existing metric")

    db_session.add_all([event, habit, metric])
    db_session.commit()

    assert event.user_id is None
    assert habit.user_id is None
    assert metric.user_id is None
