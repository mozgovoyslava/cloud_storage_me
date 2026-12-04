from datetime import datetime
from typing import Self

from pydantic import BaseModel

from domain.cloud_storage.entities.cloud_file import CloudFile
from domain.cloud_storage.enums import FileKind


class CloudFileResponse(BaseModel):
    ref: str
    name: str
    kind: FileKind
    parent_ref: str | None
    mime_type: str | None
    size_bytes: int | None
    created_at: datetime | None
    modified_at: datetime | None

    @classmethod
    def from_entity(cls, file: CloudFile) -> Self:
        return cls(
            ref=file.ref.to_raw(),
            name=file.name.to_raw(),
            kind=file.kind,
            parent_ref=file.parent_ref.to_raw() if file.parent_ref is not None else None,
            mime_type=file.mime_type,
            size_bytes=file.size.to_raw() if file.size is not None else None,
            created_at=file.created_at,
            modified_at=file.modified_at,
        )
