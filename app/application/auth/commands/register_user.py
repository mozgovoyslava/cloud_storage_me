from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from application.common.commands.base import BaseCommand, CommandHandler
from application.auth.interfaces.password_hasher import PasswordHasher
from application.common.interfaces.uow import UnitOfWork
from domain.auth.entities.password_credential import PasswordCredential
from domain.auth.password_policy import validate_new_password
from domain.user.entities.user import User
from domain.user.value_objects import Email


@dataclass(frozen=True, kw_only=True)
class RegisterUserCommand(BaseCommand[UUID]):
    email: str
    password: str = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class RegisterUserCommandHandler(CommandHandler[RegisterUserCommand, UUID]):
    uow: UnitOfWork
    password_hasher: PasswordHasher

    async def handle(self, command: RegisterUserCommand) -> UUID:
        email = Email(command.email)
        validate_new_password(command.password)
        password_hash = await self.password_hasher.hash(command.password)

        user = User.register(email=email, now=datetime.now(UTC))
        credential = PasswordCredential(
            user_id=user.id,
            password_hash=password_hash,
        )

        async with self.uow as uow:
            await uow.users.add(user)
            await uow.password_credentials.add(credential)
            await uow.commit()

        return user.id
