from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from application.common.commands.base import BaseCommand, CommandHandler
from application.common.interfaces.cipher import Cipher
from application.common.interfaces.uow import UnitOfWork
from application.cloud_storage.exceptions import (
    InvalidStorageAuthorizationAttemptError,
    StorageProviderUnavailableError,
)
from application.cloud_storage.interfaces.storage_connection_repo import (
    StorageConnectionRecord,
)
from application.cloud_storage.interfaces.storage_oauth_provider import (
    StorageOAuthProvider,
)
from application.cloud_storage.oauth_attempt import StorageAuthorizationAttempt
from domain.cloud_storage.entities.storage_connection import StorageConnection
from domain.cloud_storage.enums import ProviderType
from domain.cloud_storage.value_objects import (
    StorageCredentials,
    StorageCredentialsData,
)


@dataclass(frozen=True, kw_only=True)
class CompleteStorageAuthorizationCommand(BaseCommand[UUID]):
    user_id: UUID
    provider: ProviderType
    session_token_hash: str = field(repr=False)
    state: str = field(repr=False)
    code: str = field(repr=False)
    attempt: StorageAuthorizationAttempt = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class CompleteStorageAuthorizationCommandHandler(
    CommandHandler[CompleteStorageAuthorizationCommand, UUID],
):
    uow: UnitOfWork
    providers: Mapping[ProviderType, StorageOAuthProvider]
    cipher: Cipher

    async def handle(self, command: CompleteStorageAuthorizationCommand) -> UUID:
        attempt = command.attempt
        attempt.validate_callback(
            user_id=command.user_id,
            provider=command.provider,
            session_token_hash=command.session_token_hash,
            state=command.state,
            now=datetime.now(UTC),
        )
        if attempt.connection_id is not None:
            raise InvalidStorageAuthorizationAttemptError()

        provider = self.providers.get(attempt.provider)
        if provider is None:
            raise StorageProviderUnavailableError()

        result = await provider.complete_authorization(
            code=command.code,
            code_verifier=attempt.code_verifier,
        )
        credentials = StorageCredentials(
            StorageCredentialsData(
                access_token=result.access_token,
                refresh_token=result.refresh_token,
                expires_at=result.expires_at,
            ),
        )

        connection = StorageConnection.connect(
            user_id=attempt.user_id,
            provider=attempt.provider,
            external_account_id=result.external_account_id,
            credentials=credentials,
            now=datetime.now(UTC),
        )
        async with self.uow as uow:
            connection_id = await uow.storage_connections.save_authorization(
                self._to_record(connection),
            )
            await uow.commit()

        return connection_id

    def _to_record(self, connection: StorageConnection) -> StorageConnectionRecord:
        token_data = connection.credentials.to_raw()
        refresh_token = token_data.refresh_token
        return StorageConnectionRecord(
            id=connection.id,
            user_id=connection.user_id,
            provider=connection.provider,
            external_account_id=connection.external_account_id,
            status=connection.status,
            created_at=connection.created_at,
            encrypted_access_token=self.cipher.encrypt(token_data.access_token),
            encrypted_refresh_token=(
                self.cipher.encrypt(refresh_token) if refresh_token is not None else None
            ),
            access_token_expires_at=token_data.expires_at,
        )
