from dataclasses import dataclass

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from domain.user.entities.email_verification import EmailVerification
from domain.user.interfaces.email_verification_repo import EmailVerificationRepo
from infrastructure.postgresql.mappers.user.email_verification_mapper import EmailVerificationMapper
from infrastructure.postgresql.tables import EmailVerificationORM


@dataclass(eq=False)
class PostgresEmailVerificationRepo(EmailVerificationRepo):
    session: AsyncSession

    async def add(self, verification: EmailVerification) -> None:
        self.session.add(EmailVerificationMapper.to_orm(verification))
        await self.session.flush()

    async def get_by_token_hash(
        self,
        token_hash: str,
        *,
        for_update: bool = False,
    ) -> EmailVerification | None:
        statement = select(EmailVerificationORM).where(
            EmailVerificationORM.token_hash == token_hash,
        )

        if for_update:
            statement = statement.with_for_update().execution_options(
                populate_existing=True,
            )

        model = await self.session.scalar(statement)

        return (
            EmailVerificationMapper.to_domain(model)
            if model is not None
            else None
        )

    async def update(self, verification: EmailVerification) -> None:
        statement = (
            update(EmailVerificationORM)
            .where(EmailVerificationORM.id == verification.id)
            .values(used_at=verification.used_at)
            .returning(EmailVerificationORM.id)
        )

        updated_id = await self.session.scalar(statement)

        if updated_id is None:
            raise LookupError(
                f"Подтверждение почты {verification.id} не найдено",
            )
