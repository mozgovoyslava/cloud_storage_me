from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field

from domain.cloud_storage.entities.cloud_file import CloudFile
from domain.cloud_storage.enums import FileKind
from domain.cloud_storage.value_objects import FileName, FileRef, FileSize


FOLDER_MIME_TYPE = "application/vnd.google-apps.folder"


class GoogleDriveFileDTO(BaseModel):
    id: str
    name: str
    mime_type: str = Field(alias="mimeType")
    parents: list[str] = Field(default_factory=list)
    size_bytes: int | None = Field(default=None, alias="size")
    created_at: AwareDatetime | None = Field(default=None, alias="createdTime")
    modified_at: AwareDatetime | None = Field(default=None, alias="modifiedTime")

    @property
    def is_folder(self) -> bool:
        return self.mime_type == FOLDER_MIME_TYPE

    def to_domain(
        self,
        *,
        connection_id: UUID,
        requested_folder: FileRef,
    ) -> CloudFile:
        return CloudFile(
            connection_id=connection_id,
            ref=FileRef(self.id),
            name=FileName(self.name),
            kind=FileKind.FOLDER if self.is_folder else FileKind.FILE,
            parent_ref=FileRef(self.parents[0]) if self.parents else requested_folder,
            mime_type=self.mime_type,
            size=FileSize(self.size_bytes) if self.size_bytes is not None else None,
            created_at=self.created_at,
            modified_at=self.modified_at,
        )


class GoogleDriveFilesResponseDTO(BaseModel):
    files: list[GoogleDriveFileDTO] = Field(default_factory=list)
    next_page_token: str | None = Field(default=None, alias="nextPageToken")
