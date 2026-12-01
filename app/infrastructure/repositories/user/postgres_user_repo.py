from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from application.exceptions.auth.register_user import EmailAlreadyRegisteredError
from domain.user.entities.user import User
from domain.user.interfaces.user_repo import UserRepo
from domain.user.value_objects import Email
from infrastructure.postgresql.mappers.user.user_mapper import UserMapper
from infrastructure.postgresql.tables import UserORM


@dataclass(eq=False)
class PostgresUserRepo(UserRepo):
    session: AsyncSession

    async def add(self, user: User) -> None:
        self.session.add(UserMapper.to_orm(user))

        try:
            await self.session.flush()
        except IntegrityError as exc:
            if getattr(exc.driver_exception, "constraint_name", None) == "uq_users_email":
                raise EmailAlreadyRegisteredError() from exc
            raise

    async def get_by_id(self, user_id: UUID) -> User | None:
        model = await self.session.get(UserORM, user_id)

        return UserMapper.to_domain(model) if model is not None else None

    async def get_by_email(self, email: Email) -> User | None:
        statement = select(UserORM).where(
            UserORM.email == email.to_raw(),
        )

        model = await self.session.scalar(statement)

        return UserMapper.to_domain(model) if model is not None else None

    async def update(self, user: User) -> None:
        statement = (
            update(UserORM)
            .where(UserORM.id == user.id)
            .values(
                email=user.email.to_raw(),
                email_verified_at=user.email_verified_at,
            )
            .returning(UserORM.id)
        )

        updated_id = await self.session.scalar(statement)

        if updated_id is None:
            raise LookupError(f"Пользователь {user.id} не найден")
