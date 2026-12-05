from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from application.cloud_storage.oauth_attempt import StorageAuthorizationAttempt
from domain.cloud_storage.entities.cloud_file import CloudFile
from domain.cloud_storage.enums import ConnectionStatus, ProviderType


@dataclass(frozen=True, kw_only=True)
class StartStorageConnectionResult:
    authorization_url: str = field(repr=False)
    attempt: StorageAuthorizationAttempt = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class StorageConnectionSummary:
    id: UUID
    provider: ProviderType
    external_account_id: str
    status: ConnectionStatus
    created_at: datetime


@dataclass(frozen=True, kw_only=True)
class StorageFilesPage:
    items: list[CloudFile]
    next_cursor: str | None = None


@dataclass(frozen=True, kw_only=True)
class StorageDownload:
    filename: str
    media_type: str
    body: AsyncIterator[bytes] = field(repr=False)
