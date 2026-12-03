from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from domain.cloud_storage.entities.cloud_file import CloudFile
from domain.cloud_storage.value_objects import FileRef


@dataclass(frozen=True, kw_only=True)
class StorageFilesPage:
    items: list[CloudFile]
    next_cursor: str | None = None

class StorageFilesReader(Protocol):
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
