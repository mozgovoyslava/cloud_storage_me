from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.auth.entities.password_credential import PasswordCredential
from domain.auth.interfaces.password_credential_repo import PasswordCredentialRepo
from domain.user.value_objects import Email
from infrastructure.postgresql.mappers.auth.password_credential_mapper import PasswordCredentialMapper
from infrastructure.postgresql.tables import PasswordCredentialORM, UserORM


@dataclass(eq=False)
class PostgresPasswordCredentialRepo(PasswordCredentialRepo):
    session: AsyncSession

    async def add(self, credential: PasswordCredential) -> None:
        self.session.add(PasswordCredentialMapper.to_orm(credential))
        await self.session.flush()

    async def get_by_user_id(
        self,
        user_id: UUID,
    ) -> PasswordCredential | None:
        model = await self.session.get(PasswordCredentialORM, user_id)

        return (
            PasswordCredentialMapper.to_domain(model)
            if model is not None
            else None
        )

    async def get_by_email(self, email: Email) -> PasswordCredential | None:
        statement = (
            select(PasswordCredentialORM)
            .join(UserORM, PasswordCredentialORM.user_id == UserORM.id)
            .where(UserORM.email == email.to_raw())
        )
        model = await self.session.scalar(statement)
        return PasswordCredentialMapper.to_domain(model) if model is not None else None
