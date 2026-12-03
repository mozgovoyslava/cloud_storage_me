from dataclasses import dataclass
from uuid import UUID

from application.common.commands.base import BaseCommand, CommandHandler
from application.common.interfaces.uow import UnitOfWork


@dataclass(frozen=True, kw_only=True)
class DisconnectStorageConnectionCommand(BaseCommand[None]):
    user_id: UUID
    connection_id: UUID


@dataclass(frozen=True, kw_only=True)
class DisconnectStorageConnectionCommandHandler(
    CommandHandler[DisconnectStorageConnectionCommand, None],
):
    uow: UnitOfWork

    async def handle(self, command: DisconnectStorageConnectionCommand) -> None:
        async with self.uow as uow:
            await uow.storage_connections.delete(
                command.connection_id,
                user_id=command.user_id,
            )
            await uow.commit()