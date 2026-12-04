from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from application.common.commands.base import BaseCommand, CommandHandler
from application.cloud_storage.dto import StartStorageConnectionResult
from application.cloud_storage.exceptions import StorageProviderUnavailableError
from application.cloud_storage.interfaces.storage_oauth_provider import (
    StorageOAuthProvider,
)
from application.cloud_storage.oauth_attempt import StorageAuthorizationAttempt
from domain.cloud_storage.enums import ProviderType


@dataclass(frozen=True, kw_only=True)
class StartStorageConnectionCommand(BaseCommand[StartStorageConnectionResult]):
    user_id: UUID
    provider: ProviderType
    session_token_hash: str = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class StartStorageConnectionCommandHandler(
    CommandHandler[StartStorageConnectionCommand, StartStorageConnectionResult],
):
    providers: Mapping[ProviderType, StorageOAuthProvider]

    async def handle(
        self,
        command: StartStorageConnectionCommand,
    ) -> StartStorageConnectionResult:
        return await start_storage_authorization(
            self.providers,
            user_id=command.user_id,
            provider=command.provider,
            session_token_hash=command.session_token_hash,
        )


async def start_storage_authorization(
    providers: Mapping[ProviderType, StorageOAuthProvider],
    *,
    user_id: UUID,
    provider: ProviderType,
    session_token_hash: str,
    connection_id: UUID | None = None,
) -> StartStorageConnectionResult:
    adapter = providers.get(provider)
    if adapter is None:
        raise StorageProviderUnavailableError()

    attempt = StorageAuthorizationAttempt.create(
        user_id=user_id,
        provider=provider,
        session_token_hash=session_token_hash,
        now=datetime.now(UTC),
        connection_id=connection_id,
    )
    authorization_url = await adapter.build_authorization_url(
        state=attempt.state,
        code_verifier=attempt.code_verifier,
    )
    return StartStorageConnectionResult(
        authorization_url=authorization_url,
        attempt=attempt,
    )
