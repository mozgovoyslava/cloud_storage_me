from dataclasses import dataclass
from uuid import UUID

from application.common.interfaces.uow import UnitOfWork
from application.common.pagination import Page, PaginationParams
from application.common.queries.base import BaseQuery, QueryHandler
from application.storage_connection.dto import StorageConnectionSummary
from application.storage_connection.filters import StorageConnectionFilters


@dataclass(frozen=True, kw_only=True)
class ListStorageConnectionsQuery(BaseQuery[Page[StorageConnectionSummary]]):
    user_id: UUID
    filters: StorageConnectionFilters
    pagination: PaginationParams


@dataclass(frozen=True, kw_only=True)
class ListStorageConnectionsQueryHandler(
    QueryHandler[ListStorageConnectionsQuery, Page[StorageConnectionSummary]],
):
    uow: UnitOfWork

    async def handle(
        self,
        query: ListStorageConnectionsQuery,
    ) -> Page[StorageConnectionSummary]:
        async with self.uow as uow:
            return await uow.storage_connections.list_by_user_id(
                query.user_id,
                filters=query.filters,
                pagination=query.pagination,
            )
