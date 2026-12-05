from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from functools import partial
from urllib.parse import quote
from uuid import UUID

from httpx2 import AsyncClient

from application.cloud_storage.dto import StorageDownload, StorageFilesPage
from application.cloud_storage.exceptions import StorageResourceDownloadUnsupportedError
from application.cloud_storage.interfaces.storage_file_provider import StorageFileProvider
from application.common.pagination import MAX_PAGE_LIMIT
from domain.cloud_storage.exceptions import InvalidFileRefError
from domain.cloud_storage.value_objects import FileRef
from infrastructure.cloud_storage.interfaces.cloud_provider_client import CloudProviderClient
from infrastructure.cloud_storage.provider_errors import file_provider_errors
from infrastructure.cloud_storage.storage_file_providers.google_drive.dto import (
    GoogleDriveFileDTO,
    GoogleDriveFilesResponseDTO,
)
from infrastructure.zip_archive.archiver import ZipArchiver


SHORTCUT_MIME_TYPE = "application/vnd.google-apps.shortcut"
FILES_FIELDS = "nextPageToken,files(id,name,mimeType,parents,size,createdTime,modifiedTime)"
EXPORT_FORMATS = {
    "application/vnd.google-apps.document": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".docx",
    ),
    "application/vnd.google-apps.spreadsheet": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".xlsx",
    ),
    "application/vnd.google-apps.presentation": (
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ".pptx",
    ),
}


@dataclass(frozen=True, kw_only=True)
class GoogleDriveFileProvider(StorageFileProvider):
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
        async with self.client.open_http(access_token=access_token) as client:
            page = await self._list_page(client, folder, limit=limit, cursor=cursor)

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

    async def _list_page(
        self,
        client: AsyncClient,
        folder: FileRef,
        *,
        limit: int,
        cursor: str | None,
    ) -> GoogleDriveFilesResponseDTO:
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

        with file_provider_errors(has_cursor=cursor is not None):
            response = await client.get("files", params=params)
            response.raise_for_status()
            return GoogleDriveFilesResponseDTO.model_validate_json(response.content)

    async def _list_folder(
        self,
        client: AsyncClient,
        folder: GoogleDriveFileDTO,
    ) -> AsyncIterator[GoogleDriveFileDTO]:
        ref = FileRef(folder.id)
        cursor = None
        while True:
            page = await self._list_page(client, ref, limit=MAX_PAGE_LIMIT, cursor=cursor)
            for item in page.files:
                yield item

            cursor = page.next_page_token
            if cursor is None:
                return

    @asynccontextmanager
    async def open_download(
        self,
        *,
        access_token: str,
        ref: FileRef,
    ) -> AsyncIterator[StorageDownload]:
        async with self.client.open_http(access_token=access_token) as client:
            file = await self._get_resource(client, ref)

            if not file.is_folder:
                async with self._open_file(client, file) as download:
                    yield download
                return

            async with ZipArchiver.open_folder(
                file,
                list_children=partial(self._list_folder, client),
                open_file=partial(self._open_file, client),
            ) as archive:
                yield StorageDownload(
                    filename=archive.filename,
                    media_type=archive.media_type,
                    body=archive.body,
                )

    async def _get_resource(self, client: AsyncClient, ref: FileRef) -> GoogleDriveFileDTO:
        raw_ref = ref.to_raw()
        if raw_ref in {".", ".."}:
            raise InvalidFileRefError()

        with file_provider_errors():
            response = await client.get(
                f"files/{quote(raw_ref, safe='')}",
                params={"fields": "id,name,mimeType", "supportsAllDrives": "true"},
            )
            response.raise_for_status()
            return GoogleDriveFileDTO.model_validate_json(response.content)

    @asynccontextmanager
    async def _open_file(
        self,
        client: AsyncClient,
        file: GoogleDriveFileDTO,
    ) -> AsyncIterator[StorageDownload]:
        filename = file.name
        path = f"files/{quote(file.id, safe='')}"
        export_format = EXPORT_FORMATS.get(file.mime_type)
        if export_format is not None:
            media_type, extension = export_format
            if not filename.lower().endswith(extension):
                filename += extension
            path += "/export"
            params = {"mimeType": media_type}
        elif file.mime_type.startswith("application/vnd.google-apps."):
            raise StorageResourceDownloadUnsupportedError()
        else:
            media_type = file.mime_type
            params = {"alt": "media", "supportsAllDrives": "true"}

        with file_provider_errors():
            async with client.stream("GET", path, params=params) as response:
                response.raise_for_status()
                if export_format is None:
                    media_type = response.headers.get("content-type") or media_type
                yield StorageDownload(
                    filename=filename,
                    media_type=media_type,
                    body=response.aiter_bytes(chunk_size=256 * 1024),
                )
