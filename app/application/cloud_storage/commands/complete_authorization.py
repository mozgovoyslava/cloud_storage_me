from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from uuid import UUID

from application.common.commands.base import BaseCommand, CommandHandler
from application.common.interfaces.cipher import Cipher
from application.common.interfaces.uow import UnitOfWork
from application.cloud_storage.exceptions import (
    InvalidStorageAuthorizationAttemptError,
    StorageConnectionNotFoundError,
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

        async with self.uow as uow:
            if attempt.connection_id is None:
                connection = StorageConnection.connect(
                    user_id=attempt.user_id,
                    provider=attempt.provider,
                    external_account_id=result.external_account_id,
                    credentials=credentials,
                    now=datetime.now(UTC),
                )
                await uow.storage_connections.add(self._to_record(connection))
            else:
                stored = await uow.storage_connections.get_by_id(
                    attempt.connection_id,
                    user_id=attempt.user_id,
                    for_update=True,
                )
                if stored is None:
                    raise StorageConnectionNotFoundError()
                if stored.provider is not attempt.provider:
                    raise InvalidStorageAuthorizationAttemptError()

                connection = self._reauthorize(
                    stored,
                    external_account_id=result.external_account_id,
                    credentials=credentials,
                )
                await uow.storage_connections.update_authorization(self._to_record(connection))

            await uow.commit()

        return connection.id

    def _reauthorize(
        self,
        stored: StorageConnectionRecord,
        *,
        external_account_id: str,
        credentials: StorageCredentials,
    ) -> StorageConnection:
        encrypted_refresh_token = stored.encrypted_refresh_token
        previous_refresh_token = (
            self.cipher.decrypt(encrypted_refresh_token)
            if encrypted_refresh_token is not None
            else None
        )
        connection = StorageConnection(
            id=stored.id,
            user_id=stored.user_id,
            provider=stored.provider,
            external_account_id=stored.external_account_id,
            status=stored.status,
            created_at=stored.created_at,
            credentials=StorageCredentials(
                StorageCredentialsData(
                    access_token=self.cipher.decrypt(stored.encrypted_access_token),
                    refresh_token=previous_refresh_token,
                    expires_at=stored.access_token_expires_at,
                ),
            ),
        )
        token_data = credentials.to_raw()
        if token_data.refresh_token is None and previous_refresh_token is not None:
            credentials = StorageCredentials(
                replace(token_data, refresh_token=previous_refresh_token),
            )
        connection.reauthorize(
            external_account_id=external_account_id,
            credentials=credentials,
        )
        return connection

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
