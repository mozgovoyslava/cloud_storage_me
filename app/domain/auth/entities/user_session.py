from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid7

from domain.common.entity import Entity


@dataclass(kw_only=True)
class UserSession(Entity):
    id: UUID = field(default_factory=uuid7)
    user_id: UUID
    token_hash: str = field(repr=False)
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None

    def is_active(self, now: datetime) -> bool:
        return self.revoked_at is None and now < self.expires_at
