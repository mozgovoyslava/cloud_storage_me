from dataclasses import dataclass
from uuid import UUID

from application.common.interfaces.uow import UnitOfWork
from application.common.queries.base import BaseQuery, QueryHandler
from application.storage_connection.dto import StorageConnectionSummary


@dataclass(frozen=True, kw_only=True)
class ListStorageConnectionsQuery(BaseQuery[list[StorageConnectionSummary]]):
    user_id: UUID


@dataclass(frozen=True, kw_only=True)
class ListStorageConnectionsQueryHandler(
    QueryHandler[ListStorageConnectionsQuery, list[StorageConnectionSummary]],
):
    uow: UnitOfWork

    async def handle(
        self,
        query: ListStorageConnectionsQuery,
    ) -> list[StorageConnectionSummary]:
        async with self.uow as uow:
            return await uow.storage_connections.list_by_user_id(
                query.user_id,
            )
