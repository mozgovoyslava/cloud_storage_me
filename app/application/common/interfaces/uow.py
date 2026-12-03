from types import TracebackType
from typing import Protocol, Self

from application.storage_connection.interfaces.storage_connection_repo import (
    StorageConnectionRepo,
)
from domain.auth.interfaces.password_credential_repo import PasswordCredentialRepo
from domain.auth.interfaces.user_session_repo import UserSessionRepo
from domain.user.interfaces.email_verification_repo import EmailVerificationRepo
from domain.user.interfaces.user_repo import UserRepo


class UnitOfWork(Protocol):
    users: UserRepo
    password_credentials: PasswordCredentialRepo
    email_verifications: EmailVerificationRepo
    sessions: UserSessionRepo
    storage_connections: StorageConnectionRepo

    async def __aenter__(self) -> Self:
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        ...

    async def commit(self) -> None:
        ...
