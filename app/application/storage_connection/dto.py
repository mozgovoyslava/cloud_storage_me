from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from application.storage_connection.oauth.attempt import StorageAuthorizationAttempt
from domain.storage_connection.enums import ConnectionStatus, ProviderType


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
