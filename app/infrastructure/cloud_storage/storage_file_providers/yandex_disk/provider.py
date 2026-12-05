from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from uuid import UUID

from application.cloud_storage.dto import StorageDownload, StorageFilesPage
from application.cloud_storage.exceptions import InvalidStorageFilesCursorError
from application.cloud_storage.interfaces.storage_file_provider import StorageFileProvider
from domain.cloud_storage.value_objects import FileRef
from infrastructure.cloud_storage.clients.yandex_disk import YandexDiskClient
from infrastructure.cloud_storage.provider_errors import file_provider_errors
from infrastructure.cloud_storage.storage_file_providers.yandex_disk.dto import (
    YandexDiskDownloadLinkDTO,
    YandexDiskFileDTO,
    YandexDiskFilesResponseDTO,
)


RESOURCE_FIELDS = (
    "path,type,_embedded.limit,_embedded.total,"
    "_embedded.items.path,_embedded.items.name,_embedded.items.type,"
    "_embedded.items.mime_type,_embedded.items.size,"
    "_embedded.items.created,_embedded.items.modified"
)


@dataclass(frozen=True, kw_only=True)
class YandexDiskFileProvider(StorageFileProvider):
    client: YandexDiskClient

    async def list_children(
        self,
        *,
        connection_id: UUID,
        access_token: str,
        folder_ref: FileRef | None,
        limit: int,
        cursor: str | None,
    ) -> StorageFilesPage:
        if cursor is not None and not (cursor.isascii() and cursor.isdecimal()):
            raise InvalidStorageFilesCursorError()

        try:
            offset = int(cursor) if cursor is not None else 0
        except ValueError as exc:
            raise InvalidStorageFilesCursorError() from exc
        path = folder_ref.to_raw() if folder_ref is not None else "disk:/"

        with file_provider_errors(has_cursor=cursor is not None):
            async with self.client.open_http(access_token=access_token) as client:
                response = await client.get(
                    "resources",
                    params={"path": path, "limit": limit, "offset": offset, "fields": RESOURCE_FIELDS},
                )
                response.raise_for_status()

            page = YandexDiskFilesResponseDTO.model_validate_json(response.content)
        embedded = page.embedded
        if embedded is None or not embedded.items:
            return StorageFilesPage(items=[])

        parent_ref = FileRef(page.path)
        next_offset = offset + len(embedded.items)
        has_more = (
            next_offset < embedded.total
            if embedded.total is not None
            else len(embedded.items) >= (embedded.limit or limit)
        )
        return StorageFilesPage(
            items=[
                item.to_domain(connection_id=connection_id, parent_ref=parent_ref)
                for item in embedded.items
            ],
            next_cursor=str(next_offset) if has_more else None,
        )

    @asynccontextmanager
    async def open_download(
        self,
        *,
        access_token: str,
        ref: FileRef,
    ) -> AsyncIterator[StorageDownload]:
        with file_provider_errors():
            async with self.client.open_http(access_token=access_token) as api_client:
                metadata = await api_client.get(
                    "resources",
                    params={"path": ref.to_raw(), "fields": "path,name,type,mime_type"},
                )
                metadata.raise_for_status()
                file = YandexDiskFileDTO.model_validate_json(metadata.content)
                link_response = await api_client.get("resources/download", params={"path": file.path})
                link_response.raise_for_status()
                link = YandexDiskDownloadLinkDTO.model_validate_json(link_response.content)

            filename = f"{file.name}.zip" if file.is_folder else file.name
            fallback_type = "application/zip" if file.is_folder else file.mime_type
            async with (
                self.client.open_download_http() as download_client,
                download_client.stream("GET", str(link.href)) as response,
            ):
                response.raise_for_status()
                yield StorageDownload(
                    filename=filename,
                    media_type=(
                        response.headers.get("content-type")
                        or fallback_type
                        or "application/octet-stream"
                    ),
                    body=response.aiter_bytes(chunk_size=256 * 1024),
                )
