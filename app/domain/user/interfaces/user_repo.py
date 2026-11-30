from typing import Protocol
from uuid import UUID

from domain.user.entities.user import User
from domain.user.value_objects import Email


class UserRepo(Protocol):
    async def add(self, user: User) -> None:
        ...

    async def get_by_id(self, user_id: UUID) -> User | None:
        ...

    async def get_by_email(self, email: Email) -> User | None:
        ...

    async def update(self, user: User) -> None:
        ...
