from dataclasses import dataclass

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from domain.auth.entities.user_session import UserSession
from domain.auth.interfaces.user_session_repo import UserSessionRepo
from infrastructure.postgresql.mappers.auth.user_session_mapper import UserSessionMapper
from infrastructure.postgresql.tables import UserSessionORM


@dataclass(eq=False)
class PostgresUserSessionRepo(UserSessionRepo):
    session: AsyncSession

    async def add(self, session: UserSession) -> None:
        self.session.add(UserSessionMapper.to_orm(session))
        await self.session.flush()

    async def get_by_token_hash(
        self,
        token_hash: str,
    ) -> UserSession | None:
        statement = select(UserSessionORM).where(
            UserSessionORM.token_hash == token_hash,
        )

        model = await self.session.scalar(statement)

        return (
            UserSessionMapper.to_domain(model)
            if model is not None
            else None
        )

    async def update(self, session: UserSession) -> None:
        statement = (
            update(UserSessionORM)
            .where(UserSessionORM.id == session.id)
            .values(revoked_at=session.revoked_at)
            .returning(UserSessionORM.id)
        )

        updated_id = await self.session.scalar(statement)

        if updated_id is None:
            raise LookupError(f"Сессия {session.id} не найдена")
