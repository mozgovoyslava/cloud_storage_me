from dataclasses import dataclass, field
from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.interfaces.uow import UnitOfWork
from infrastructure.repositories.auth.postgres_password_credential_repo import PostgresPasswordCredentialRepo
from infrastructure.repositories.auth.postgres_user_session_repo import PostgresUserSessionRepo
from infrastructure.repositories.user.postgres_email_verification_repo import PostgresEmailVerificationRepo
from infrastructure.repositories.user.postgres_user_repo import PostgresUserRepo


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

    async def rollback(self) -> None:
        await self._get_session().rollback()

    def _get_session(self) -> AsyncSession:
        if self._session is None:
            raise RuntimeError(
                "UnitOfWork нужно использовать внутри async with",
            )

        return self._session
