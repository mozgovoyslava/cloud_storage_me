from typing import Protocol
from uuid import UUID

from domain.auth.entities.password_credential import PasswordCredential


class PasswordCredentialRepo(Protocol):
    async def add(self, credential: PasswordCredential) -> None:
        ...

    async def get_by_user_id(
        self,
        user_id: UUID,
    ) -> PasswordCredential | None:
        ...
