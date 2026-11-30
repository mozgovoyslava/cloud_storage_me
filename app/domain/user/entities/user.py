from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid7

from domain.common.entity import Entity
from domain.user.value_objects import Email


@dataclass(kw_only=True)
class User(Entity):
    id: UUID = field(default_factory=uuid7)
    email: Email
    created_at: datetime
    email_verified_at: datetime | None = None

    def verify_email(self, now: datetime) -> None:
        if self.email_verified_at is None:
            self.email_verified_at = now
