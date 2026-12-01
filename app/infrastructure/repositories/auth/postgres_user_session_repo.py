from dataclasses import dataclass
from datetime import datetime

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

        return UserSessionMapper.to_domain(model) if model is not None else None

    async def revoke_by_token_hash(
        self,
        token_hash: str,
        revoked_at: datetime,
    ) -> None:
        statement = (
            update(UserSessionORM)
            .where(
                UserSessionORM.token_hash == token_hash,
                UserSessionORM.revoked_at.is_(None),
                UserSessionORM.expires_at > revoked_at,
            )
            .values(revoked_at=revoked_at)
        )
        await self.session.execute(statement)
