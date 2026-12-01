from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe

from application.commands.base import BaseCommand, CommandHandler
from application.exceptions.auth.login import InvalidCredentialsError
from application.interfaces.password_hasher import PasswordHasher
from application.interfaces.uow import UnitOfWork
from domain.auth.entities.user_session import UserSession
from domain.user.value_objects import Email


SESSION_LIFETIME = timedelta(hours=24)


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
            user = await uow.users.get_by_email(email)
            credential = (
                await uow.password_credentials.get_by_user_id(user.id)
                if user is not None
                else None
            )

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
            now = datetime.now(UTC)
            session = UserSession(
                user_id=credential.user_id,
                token_hash=sha256(token.encode("ascii")).hexdigest(),
                created_at=now,
                expires_at=now + SESSION_LIFETIME,
            )
            await uow.sessions.add(session)
            await uow.commit()

        return LoginResult(session_token=token, expires_at=session.expires_at)