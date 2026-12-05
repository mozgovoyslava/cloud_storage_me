from collections.abc import Mapping
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from application.cloud_storage.dto import StorageDownload
from application.cloud_storage.exceptions import (
    StorageAccessTokenExpiredError,
    StorageConnectionNotFoundError,
    StorageConnectionReauthRequiredError,
    StorageProviderUnavailableError,
)
from application.cloud_storage.interfaces.storage_file_provider import StorageFileProvider
from application.common.interfaces.cipher import Cipher
from application.common.interfaces.uow import UnitOfWork
from application.common.queries.base import BaseQuery, QueryHandler
from domain.cloud_storage.enums import ConnectionStatus, ProviderType
from domain.cloud_storage.value_objects import FileRef


@dataclass(frozen=True, kw_only=True)
class DownloadStorageResourceQuery(BaseQuery[AbstractAsyncContextManager[StorageDownload]]):
    user_id: UUID
    connection_id: UUID
    ref: FileRef


@dataclass(frozen=True, kw_only=True)
class DownloadStorageResourceQueryHandler(
    QueryHandler[DownloadStorageResourceQuery, AbstractAsyncContextManager[StorageDownload]],
):
    uow: UnitOfWork
    file_providers: Mapping[ProviderType, StorageFileProvider]
    cipher: Cipher

    async def handle(
        self,
        query: DownloadStorageResourceQuery,
    ) -> AbstractAsyncContextManager[StorageDownload]:
        async with self.uow as uow:
            connection = await uow.storage_connections.get_by_id(
                query.connection_id,
                user_id=query.user_id,
            )

        if connection is None:
            raise StorageConnectionNotFoundError()

        if connection.status is ConnectionStatus.REAUTH_REQUIRED:
            raise StorageConnectionReauthRequiredError()

        if connection.access_token_expires_at <= datetime.now(UTC):
            raise StorageAccessTokenExpiredError()

        provider = self.file_providers.get(connection.provider)
        if provider is None:
            raise StorageProviderUnavailableError()

        return provider.open_download(
            access_token=self.cipher.decrypt(connection.encrypted_access_token),
            ref=query.ref,
        )
