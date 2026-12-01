from typing import Protocol

from domain.auth.value_objects import PasswordHash


class PasswordHasher(Protocol):
    async def hash(self, password: str) -> PasswordHash:
        ...

    async def verify(self, password: str, password_hash: PasswordHash) -> bool:
        ...