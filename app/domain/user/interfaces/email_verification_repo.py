from typing import Protocol

from domain.user.entities.email_verification import EmailVerification


class EmailVerificationRepo(Protocol):
    async def add(self, verification: EmailVerification) -> None:
        ...

    async def get_by_token_hash(
        self,
        token_hash: str,
        *,
        for_update: bool = False,
    ) -> EmailVerification | None:
        ...

    async def update(self, verification: EmailVerification) -> None:
        ...
