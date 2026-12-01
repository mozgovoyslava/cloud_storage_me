from dataclasses import dataclass, field
from datetime import UTC, datetime
from secrets import token_urlsafe

from application.common.commands.base import BaseCommand, CommandHandler
from application.auth.exceptions.login import InvalidCredentialsError
from application.auth.interfaces.password_hasher import PasswordHasher
from application.common.interfaces.uow import UnitOfWork
from application.auth.session import hash_session_token
from domain.auth.entities.user_session import UserSession
from domain.user.value_objects import Email


@dataclass(frozen=True, kw_only=True)
class LoginResult:
    session_token: str = field(repr=False)
    expires_at: datetime


@dataclass(frozen=True, kw_only=True)
class LoginCommand(BaseCommand[LoginResult]):
    email: str
    password: str = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class LoginCommandHandler(CommandHandler[LoginCommand, LoginResult]):
    uow: UnitOfWork
    password_hasher: PasswordHasher

    async def handle(self, command: LoginCommand) -> LoginResult:
        email = Email(command.email)

        async with self.uow as uow:
            credential = await uow.password_credentials.get_by_email(email)

            if credential is None:
                # Сохраняем сопоставимую стоимость проверки для неизвестного email.
                await self.password_hasher.hash(command.password)
                raise InvalidCredentialsError()

            if not await self.password_hasher.verify(
                command.password,
                credential.password_hash,
            ):
                raise InvalidCredentialsError()

            token = token_urlsafe(32)
            session = UserSession.create(
                user_id=credential.user_id,
                token_hash=hash_session_token(token),
                now=datetime.now(UTC),
            )
            await uow.sessions.add(session)
            await uow.commit()

        return LoginResult(session_token=token, expires_at=session.expires_at)
