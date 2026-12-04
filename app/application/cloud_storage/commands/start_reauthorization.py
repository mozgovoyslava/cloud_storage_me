from collections.abc import Mapping
from dataclasses import dataclass, field
from uuid import UUID

from application.cloud_storage.commands.start_connection import start_storage_authorization
from application.cloud_storage.dto import StartStorageConnectionResult
from application.cloud_storage.exceptions import StorageConnectionNotFoundError
from application.cloud_storage.interfaces.storage_oauth_provider import StorageOAuthProvider
from application.common.commands.base import BaseCommand, CommandHandler
from application.common.interfaces.uow import UnitOfWork
from domain.cloud_storage.enums import ProviderType


@dataclass(frozen=True, kw_only=True)
class StartStorageReauthorizationCommand(BaseCommand[StartStorageConnectionResult]):
    user_id: UUID
    connection_id: UUID
    session_token_hash: str = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class StartStorageReauthorizationCommandHandler(
    CommandHandler[StartStorageReauthorizationCommand, StartStorageConnectionResult],
):
    uow: UnitOfWork
    providers: Mapping[ProviderType, StorageOAuthProvider]

    async def handle(
        self,
        command: StartStorageReauthorizationCommand,
    ) -> StartStorageConnectionResult:
        async with self.uow as uow:
            connection = await uow.storage_connections.get_by_id(
                command.connection_id,
                user_id=command.user_id,
            )
        if connection is None:
            raise StorageConnectionNotFoundError()

        return await start_storage_authorization(
            self.providers,
            user_id=command.user_id,
            provider=connection.provider,
            session_token_hash=command.session_token_hash,
            connection_id=connection.id,
        )
