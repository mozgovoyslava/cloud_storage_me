from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from application.common.commands.base import BaseCommand, CommandHandler
from application.storage_connection.dto import StartStorageConnectionResult
from application.storage_connection.exceptions import StorageProviderUnavailableError
from application.storage_connection.interfaces.storage_oauth_provider import (
    StorageOAuthProvider,
)
from application.storage_connection.oauth.attempt import StorageAuthorizationAttempt
from domain.storage_connection.enums import ProviderType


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
        provider = self.providers.get(command.provider)
        if provider is None:
            raise StorageProviderUnavailableError()

        attempt = StorageAuthorizationAttempt.create(
            user_id=command.user_id,
            provider=command.provider,
            session_token_hash=command.session_token_hash,
            now=datetime.now(UTC),
        )
        authorization_url = await provider.build_authorization_url(
            state=attempt.state,
            code_verifier=attempt.code_verifier,
        )
        return StartStorageConnectionResult(
            authorization_url=authorization_url,
            attempt=attempt,
        )
