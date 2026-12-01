from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from domain.user.entities.email_verification import EmailVerification
from domain.user.value_objects import Email


NOW = datetime(2026, 1, 1, tzinfo=UTC)
DEADLINE = NOW + timedelta(minutes=30)


@pytest.mark.parametrize(
    ("used_at", "checked_at", "expected"),
    [
        (None, DEADLINE - timedelta(microseconds=1), True),
        (None, DEADLINE, False),
        (None, DEADLINE + timedelta(seconds=1), False),
        (NOW, NOW, False),
    ],
)
def test_verification_is_active_only_while_unused_and_unexpired(used_at, checked_at, expected):
    verification = EmailVerification(
        user_id=uuid4(),
        email=Email("user@example.org"),
        token_hash="secret-hash",
        created_at=NOW,
        expires_at=DEADLINE,
        used_at=used_at,
    )

    assert verification.is_active(checked_at) is expected
