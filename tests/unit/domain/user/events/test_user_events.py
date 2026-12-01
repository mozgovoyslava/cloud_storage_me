from datetime import UTC, datetime
from uuid import uuid4

import pytest

from domain.user.events import UserEmailVerified, UserRegistered
from domain.user.value_objects import Email


@pytest.mark.parametrize("event_type", [UserRegistered, UserEmailVerified])
def test_event_records_user_and_generates_its_own_id_and_timestamp(event_type):
    user_id = uuid4()
    email = Email("user@example.org")
    before = datetime.now(UTC)

    event = event_type(user_id=user_id, email=email)

    assert event.user_id == user_id
    assert event.email == email
    assert event.event_id != event_type(user_id=user_id, email=email).event_id
    assert event.event_timestamp.tzinfo == UTC
    assert before <= event.event_timestamp <= datetime.now(UTC)
