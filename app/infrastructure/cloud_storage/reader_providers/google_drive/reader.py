from dataclasses import dataclass
from uuid import UUID

from application.cloud_storage.interfaces.storage_files_reader import (
    StorageFilesPage,
    StorageFilesReader,
)
from domain.cloud_storage.value_objects import FileRef
from infrastructure.cloud_storage.interfaces.cloud_provider_client import CloudProviderClient
from infrastructure.cloud_storage.reader_providers.google_drive.dto import GoogleDriveFilesResponseDTO


SHORTCUT_MIME_TYPE = "application/vnd.google-apps.shortcut"
FILES_FIELDS = "nextPageToken,files(id,name,mimeType,parents,size,createdTime,modifiedTime)"


@dataclass(frozen=True, kw_only=True)
class GoogleDriveFilesReader(StorageFilesReader):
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
        folder = folder_ref if folder_ref is not None else FileRef("root")
        folder_id = folder.to_raw().replace("\\", "\\\\").replace("'", "\\'")

        params: dict[str, str | int] = {
            "q": (
                f"'{folder_id}' in parents and trashed = false "
                f"and mimeType != '{SHORTCUT_MIME_TYPE}'"
            ),
            "spaces": "drive",
            "fields": FILES_FIELDS,
            "pageSize": limit,
        }
        if cursor is not None:
            params["pageToken"] = cursor

        async with self.client.open_http(access_token=access_token) as client:
            response = await client.get("files", params=params)
            response.raise_for_status()

        page = GoogleDriveFilesResponseDTO.model_validate_json(response.content)
        return StorageFilesPage(
            items=[
                item.to_domain(
                    connection_id=connection_id,
                    requested_folder=folder,
                )
                for item in page.files
            ],
            next_cursor=page.next_page_token,
        )
