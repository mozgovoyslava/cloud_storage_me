from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol
from uuid import UUID

from application.common.pagination import Page, PaginationParams
from application.cloud_storage.dto import StorageConnectionSummary
from application.cloud_storage.filters import StorageConnectionFilters
from domain.cloud_storage.enums import ConnectionStatus, ProviderType


@dataclass(frozen=True, kw_only=True)
class StorageConnectionRecord:
    id: UUID
    user_id: UUID
    provider: ProviderType
    external_account_id: str
    status: ConnectionStatus
    created_at: datetime
    encrypted_access_token: str = field(repr=False)
    encrypted_refresh_token: str | None = field(repr=False)
    access_token_expires_at: datetime


class StorageConnectionRepo(Protocol):
    async def add(self, connection: StorageConnectionRecord) -> None:
        ...

    async def get_by_id(
        self,
        connection_id: UUID,
        *,
        user_id: UUID,
        for_update: bool = False,
    ) -> StorageConnectionRecord | None:
        ...

    async def list_by_user_id(
        self,
        user_id: UUID,
        *,
        filters: StorageConnectionFilters,
        pagination: PaginationParams,
    ) -> Page[StorageConnectionSummary]:
        ...

    async def update(self, connection: StorageConnectionRecord) -> None:
        """Сохранить статус существующего подключения."""
        ...

    async def update_authorization(self, connection: StorageConnectionRecord) -> None:
        """Сохранить статус и зашифрованные токены одной операцией."""
        ...

    async def delete(
        self,
        connection_id: UUID,
        *,
        user_id: UUID,
    ) -> None:
        """Удалить подключение владельца. Отсутствие записи допустимо."""
        ...
