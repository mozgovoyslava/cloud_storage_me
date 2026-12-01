from datetime import datetime
from typing import Protocol

from domain.auth.entities.user_session import UserSession


class UserSessionRepo(Protocol):
    async def add(self, session: UserSession) -> None:
        ...

    async def get_by_token_hash(
        self,
        token_hash: str,
    ) -> UserSession | None:
        ...

    async def revoke_by_token_hash(
        self,
        token_hash: str,
        revoked_at: datetime,
    ) -> None:
        ...
