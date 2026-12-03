from dataclasses import dataclass

from domain.storage_connection.enums import ConnectionStatus, ProviderType


@dataclass(frozen=True, kw_only=True)
class StorageConnectionFilters:
    provider: ProviderType | None = None
    status: ConnectionStatus | None = None
