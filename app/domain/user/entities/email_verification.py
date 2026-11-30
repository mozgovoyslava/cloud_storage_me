from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid7

from domain.common.entity import Entity
from domain.user.value_objects import Email


@dataclass(kw_only=True)
class EmailVerification(Entity):
    id: UUID = field(default_factory=uuid7)
    user_id: UUID
    email: Email
    token_hash: str = field(repr=False)
    created_at: datetime
    expires_at: datetime
    used_at: datetime | None = None

    def is_active(self, now: datetime) -> bool:
        return self.used_at is None and now < self.expires_at
