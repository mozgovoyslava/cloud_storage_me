from dataclasses import dataclass, field
from datetime import UTC, datetime

from application.common.commands.base import BaseCommand, CommandHandler
from application.common.interfaces.uow import UnitOfWork
from application.auth.session import hash_session_token


@dataclass(frozen=True, kw_only=True)
class LogoutCommand(BaseCommand[None]):
    session_token: str | None = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class LogoutCommandHandler(CommandHandler[LogoutCommand, None]):
    uow: UnitOfWork

    async def handle(self, command: LogoutCommand) -> None:
        if not command.session_token:
            return

        async with self.uow as uow:
            await uow.sessions.revoke_by_token_hash(
                token_hash=hash_session_token(command.session_token),
                revoked_at=datetime.now(UTC),
            )
            await uow.commit()