from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Self
from uuid import UUID, uuid7

from domain.common.entity import Entity


SESSION_LIFETIME = timedelta(hours=24)


@dataclass(kw_only=True)
class UserSession(Entity):
    id: UUID = field(default_factory=uuid7)
    user_id: UUID
    token_hash: str = field(repr=False)
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None

    @classmethod
    def create(cls, *, user_id: UUID, token_hash: str, now: datetime) -> Self:
        return cls(
            user_id=user_id,
            token_hash=token_hash,
            created_at=now,
            expires_at=now + SESSION_LIFETIME,
        )

    def is_active(self, now: datetime) -> bool:
        return self.revoked_at is None and now < self.expires_at
