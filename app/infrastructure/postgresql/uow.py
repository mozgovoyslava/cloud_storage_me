from dataclasses import dataclass, field
from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.common.interfaces.uow import UnitOfWork
from infrastructure.postgresql.repositories.auth.postgres_password_credential_repo import PostgresPasswordCredentialRepo
from infrastructure.postgresql.repositories.auth.postgres_user_session_repo import PostgresUserSessionRepo
from infrastructure.postgresql.repositories.storage_connection.postgres_storage_connection_repo import (
    PostgresStorageConnectionRepo,
)
from infrastructure.postgresql.repositories.user.postgres_email_verification_repo import PostgresEmailVerificationRepo
from infrastructure.postgresql.repositories.user.postgres_user_repo import PostgresUserRepo


@dataclass(eq=False, kw_only=True)
class PostgresUoW(UnitOfWork):
    session_factory: async_sessionmaker[AsyncSession] = field(
        repr=False,
    )
    _session: AsyncSession | None = field(
        default=None,
        init=False,
        repr=False,
    )

    async def __aenter__(self) -> Self:
        if self._session is not None:
            raise RuntimeError("UnitOfWork уже открыт")

        session = self.session_factory()

        try:
            self.users = PostgresUserRepo(session)
            self.password_credentials = PostgresPasswordCredentialRepo(
                session,
            )
            self.email_verifications = PostgresEmailVerificationRepo(
                session,
            )
            self.sessions = PostgresUserSessionRepo(session)
            self.storage_connections = PostgresStorageConnectionRepo(session)
        except BaseException:
            await session.close()
            raise

        self._session = session
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        session = self._get_session()
        self._session = None

        try:
            await session.rollback()
        finally:
            await session.close()

    async def commit(self) -> None:
        await self._get_session().commit()

    def _get_session(self) -> AsyncSession:
        if self._session is None:
            raise RuntimeError(
                "UnitOfWork нужно использовать внутри async with",
            )

        return self._session
