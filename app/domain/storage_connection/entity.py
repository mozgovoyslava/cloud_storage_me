from dataclasses import dataclass, field
from datetime import datetime
from typing import Self
from uuid import UUID, uuid7

from domain.common.entity import Entity
from domain.storage_connection.enums import ConnectionStatus, ProviderType
from domain.storage_connection.exceptions import (
    InvalidExternalAccountIdError,
    StorageConnectionAccountMismatchError,
)
from domain.storage_connection.value_objects import StorageCredentials


@dataclass(kw_only=True)
class StorageConnection(Entity):
    id: UUID = field(default_factory=uuid7)
    user_id: UUID
    provider: ProviderType
    external_account_id: str
    status: ConnectionStatus
    created_at: datetime
    credentials: StorageCredentials = field(repr=False)

    def __post_init__(self) -> None:
        if (
            not isinstance(self.external_account_id, str)
            or not self.external_account_id.strip()
        ):
            raise InvalidExternalAccountIdError()

    @classmethod
    def connect(
        cls,
        *,
        user_id: UUID,
        provider: ProviderType,
        external_account_id: str,
        credentials: StorageCredentials,
        now: datetime,
    ) -> Self:
        return cls(
            user_id=user_id,
            provider=provider,
            external_account_id=external_account_id,
            status=ConnectionStatus.ACTIVE,
            created_at=now,
            credentials=credentials,
        )

    def require_reauth(self) -> None:
        self.status = ConnectionStatus.REAUTH_REQUIRED

    def reauthorize(
        self,
        *,
        external_account_id: str,
        credentials: StorageCredentials,
    ) -> None:
        if external_account_id != self.external_account_id:
            raise StorageConnectionAccountMismatchError()

        self.credentials = credentials
        self.status = ConnectionStatus.ACTIVE