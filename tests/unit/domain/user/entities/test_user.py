from datetime import UTC, datetime, timedelta

from domain.user.entities.user import User
from domain.user.value_objects import Email


NOW = datetime(2026, 1, 1, tzinfo=UTC)


def test_register_creates_unverified_user():
    email = Email("user@example.org")
    user = User.register(email=email, now=NOW)

    assert user.email == email
    assert user.created_at == NOW
    assert user.email_verified_at is None
    assert user.id != User.register(email=email, now=NOW).id


def test_verify_email_preserves_first_confirmation_time():
    user = User.register(email=Email("user@example.org"), now=NOW)
    first_confirmation = NOW + timedelta(minutes=5)

    user.verify_email(first_confirmation)
    user.verify_email(first_confirmation + timedelta(minutes=1))

    assert user.email_verified_at == first_confirmation
