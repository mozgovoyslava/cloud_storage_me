from typing import Annotated, Literal
from uuid import UUID

from pydantic import AnyUrl, AwareDatetime, BaseModel, Field, UrlConstraints

from domain.cloud_storage.entities.cloud_file import CloudFile
from domain.cloud_storage.enums import FileKind
from domain.cloud_storage.value_objects import FileName, FileRef, FileSize


class YandexDiskFileDTO(BaseModel):
    path: str
    name: str
    resource_type: Literal["file", "dir"] = Field(alias="type")
    mime_type: str | None = None
    size_bytes: int | None = Field(default=None, alias="size")
    created_at: AwareDatetime | None = Field(default=None, alias="created")
    modified_at: AwareDatetime | None = Field(default=None, alias="modified")

    @property
    def is_folder(self) -> bool:
        return self.resource_type == "dir"

    def to_domain(
        self,
        *,
        connection_id: UUID,
        parent_ref: FileRef,
    ) -> CloudFile:
        return CloudFile(
            connection_id=connection_id,
            ref=FileRef(self.path),
            name=FileName(self.name),
            kind=FileKind.FOLDER if self.is_folder else FileKind.FILE,
            parent_ref=parent_ref,
            mime_type=self.mime_type,
            size=FileSize(self.size_bytes) if self.size_bytes is not None else None,
            created_at=self.created_at,
            modified_at=self.modified_at,
        )


class YandexDiskResourceListDTO(BaseModel):
    items: list[YandexDiskFileDTO] = Field(default_factory=list)
    limit: int | None = Field(default=None, ge=1)
    total: int | None = Field(default=None, ge=0)


class YandexDiskFilesResponseDTO(BaseModel):
    path: str
    resource_type: Literal["dir"] = Field(alias="type")
    embedded: YandexDiskResourceListDTO | None = Field(default=None, alias="_embedded")


class YandexDiskDownloadLinkDTO(BaseModel):
    href: Annotated[AnyUrl, UrlConstraints(allowed_schemes=["https"], host_required=True)]
