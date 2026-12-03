from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from domain.cloud_storage.enums import FileKind
from domain.cloud_storage.value_objects import FileName, FileRef, FileSize
from domain.common.entity import Entity


@dataclass(frozen=True, kw_only=True)
class CloudFile(Entity):
    connection_id: UUID
    ref: FileRef
    name: FileName
    kind: FileKind
    parent_ref: FileRef | None = None
    mime_type: str | None = None
    size: FileSize | None = None
    created_at: datetime | None = None
    modified_at: datetime | None = None
