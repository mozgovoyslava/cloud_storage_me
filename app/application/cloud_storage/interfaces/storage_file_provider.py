from contextlib import AbstractAsyncContextManager
from typing import Protocol
from uuid import UUID

from application.cloud_storage.dto import StorageDownload, StorageFilesPage
from domain.cloud_storage.value_objects import FileRef


class StorageFileProvider(Protocol):
    async def list_children(
        self,
        *,
        connection_id: UUID,
        access_token: str,
        folder_ref: FileRef | None,
        limit: int,
        cursor: str | None,
    ) -> StorageFilesPage:
        ...

    def open_download(
        self,
        *,
        access_token: str,
        ref: FileRef,
    ) -> AbstractAsyncContextManager[StorageDownload]:
        """Открыть поток файла или архива папки."""
        ...
