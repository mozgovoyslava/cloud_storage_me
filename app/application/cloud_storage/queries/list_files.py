from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from application.cloud_storage.dto import StorageFilesPage
from application.cloud_storage.exceptions import (
    StorageAccessTokenExpiredError,
    StorageConnectionNotFoundError,
    StorageConnectionReauthRequiredError,
    StorageProviderUnavailableError,
)
from application.cloud_storage.interfaces.storage_file_provider import StorageFileProvider
from application.common.interfaces.cipher import Cipher
from application.common.interfaces.uow import UnitOfWork
from application.common.pagination import DEFAULT_PAGE_LIMIT
from application.common.queries.base import BaseQuery, QueryHandler
from domain.cloud_storage.enums import ConnectionStatus, ProviderType
from domain.cloud_storage.value_objects import FileRef


@dataclass(frozen=True, kw_only=True)
class ListStorageFilesQuery(BaseQuery[StorageFilesPage]):
    user_id: UUID
    connection_id: UUID
    folder_ref: FileRef | None = None
    limit: int = DEFAULT_PAGE_LIMIT
    cursor: str | None = None


@dataclass(frozen=True, kw_only=True)
class ListStorageFilesQueryHandler(QueryHandler[ListStorageFilesQuery, StorageFilesPage]):
    uow: UnitOfWork
    file_providers: Mapping[ProviderType, StorageFileProvider]
    cipher: Cipher

    async def handle(self, query: ListStorageFilesQuery) -> StorageFilesPage:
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

        return await provider.list_children(
            connection_id=connection.id,
            access_token=self.cipher.decrypt(connection.encrypted_access_token),
            folder_ref=query.folder_ref,
            limit=query.limit,
            cursor=query.cursor,
        )
