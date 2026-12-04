from dataclasses import dataclass
from uuid import UUID

from application.cloud_storage.interfaces.storage_files_reader import (
    StorageFilesPage,
    StorageFilesReader,
)
from domain.cloud_storage.value_objects import FileRef
from infrastructure.cloud_storage.interfaces.cloud_provider_client import CloudProviderClient
from infrastructure.cloud_storage.reader_providers.yandex_disk.dto import YandexDiskFilesResponseDTO


RESOURCE_FIELDS = (
    "path,type,_embedded.limit,_embedded.total,"
    "_embedded.items.path,_embedded.items.name,_embedded.items.type,"
    "_embedded.items.mime_type,_embedded.items.size,"
    "_embedded.items.created,_embedded.items.modified"
)


@dataclass(frozen=True, kw_only=True)
class YandexDiskFilesReader(StorageFilesReader):
    client: CloudProviderClient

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
            raise ValueError("Некорректный курсор Яндекс Диска")

        offset = int(cursor) if cursor is not None else 0
        path = folder_ref.to_raw() if folder_ref is not None else "disk:/"
        params = {
            "path": path,
            "limit": limit,
            "offset": offset,
            "fields": RESOURCE_FIELDS,
        }

        async with self.client.open_http(access_token=access_token) as client:
            response = await client.get("resources", params=params)
            response.raise_for_status()

        page = YandexDiskFilesResponseDTO.model_validate_json(response.content)
        embedded = page.embedded
        if embedded is None or not embedded.items:
            return StorageFilesPage(items=[])

        parent_ref = FileRef(page.path)
        items = [
            item.to_domain(connection_id=connection_id, parent_ref=parent_ref)
            for item in embedded.items
        ]
        next_offset = offset + len(items)
        if embedded.total is None:
            has_more = len(items) >= (embedded.limit or limit)
        else:
            has_more = next_offset < embedded.total

        return StorageFilesPage(
            items=items,
            next_cursor=str(next_offset) if has_more else None,
        )
