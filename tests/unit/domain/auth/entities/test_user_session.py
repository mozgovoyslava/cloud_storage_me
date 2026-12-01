from datetime import UTC, datetime, timedelta
from uuid import uuid4

from domain.auth.entities.user_session import UserSession


NOW = datetime(2026, 1, 1, tzinfo=UTC)


def test_create_session_for_one_day():
    user_id = uuid4()
    session = UserSession.create(user_id=user_id, token_hash="secret-hash", now=NOW)

    assert session.user_id == user_id
    assert session.token_hash == "secret-hash"
    assert session.created_at == NOW
    assert session.expires_at == NOW + timedelta(hours=24)
    assert session.revoked_at is None
    assert "secret-hash" not in repr(session)


def test_session_expires_at_exact_deadline():
    session = UserSession.create(user_id=uuid4(), token_hash="hash", now=NOW)

    assert session.is_active(session.expires_at - timedelta(microseconds=1))
    assert not session.is_active(session.expires_at)
    assert not session.is_active(session.expires_at + timedelta(seconds=1))


def test_revoked_session_is_inactive_before_deadline():
    session = UserSession.create(user_id=uuid4(), token_hash="hash", now=NOW)
    session.revoked_at = NOW

    assert not session.is_active(NOW)
