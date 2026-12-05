from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from application.common.pagination import Page, PaginationParams
from application.cloud_storage.dto import StorageConnectionSummary
from application.cloud_storage.filters import StorageConnectionFilters
from application.cloud_storage.interfaces.storage_connection_repo import (
    StorageConnectionRecord,
    StorageConnectionRepo,
)
from infrastructure.postgresql.mappers.storage_connection.storage_connection_mapper import (
    StorageConnectionMapper,
)
from infrastructure.postgresql.tables import StorageConnectionORM


@dataclass(eq=False)
class PostgresStorageConnectionRepo(StorageConnectionRepo):
    session: AsyncSession

    async def save_authorization(self, connection: StorageConnectionRecord) -> UUID:
        statement = insert(StorageConnectionORM).values(StorageConnectionMapper.to_values(connection))
        incoming = statement.excluded
        statement = statement.on_conflict_do_update(
            index_elements=[
                StorageConnectionORM.user_id,
                StorageConnectionORM.provider,
                StorageConnectionORM.external_account_id,
            ],
            set_={
                "status": incoming.status,
                "encrypted_access_token": incoming.encrypted_access_token,
                "encrypted_refresh_token": func.coalesce(
                    incoming.encrypted_refresh_token,
                    StorageConnectionORM.encrypted_refresh_token,
                ),
                "access_token_expires_at": incoming.access_token_expires_at,
            },
        ).returning(StorageConnectionORM.id)
        return (await self.session.execute(statement)).scalar_one()

    async def get_by_id(
        self,
        connection_id: UUID,
        *,
        user_id: UUID,
    ) -> StorageConnectionRecord | None:
        statement = select(StorageConnectionORM).where(
            StorageConnectionORM.id == connection_id,
            StorageConnectionORM.user_id == user_id,
        )
        model = await self.session.scalar(statement)

        return StorageConnectionMapper.to_record(model) if model is not None else None

    async def list_by_user_id(
        self,
        user_id: UUID,
        *,
        filters: StorageConnectionFilters,
        pagination: PaginationParams,
    ) -> Page[StorageConnectionSummary]:
        conditions = [StorageConnectionORM.user_id == user_id]
        if filters.provider is not None:
            conditions.append(StorageConnectionORM.provider == filters.provider)
        if filters.status is not None:
            conditions.append(StorageConnectionORM.status == filters.status)

        count_statement = select(func.count()).select_from(StorageConnectionORM).where(*conditions)
        total = (await self.session.execute(count_statement)).scalar_one()
        if pagination.offset >= total:
            return Page(items=[], total=total, pagination=pagination)

        statement = (
            select(
                StorageConnectionORM.id,
                StorageConnectionORM.provider,
                StorageConnectionORM.external_account_id,
                StorageConnectionORM.status,
                StorageConnectionORM.created_at,
            )
            .where(*conditions)
            .order_by(
                StorageConnectionORM.created_at.desc(),
                StorageConnectionORM.id.desc(),
            )
            .offset(pagination.offset)
            .limit(pagination.limit)
        )
        result = await self.session.execute(statement)
        items = [StorageConnectionSummary(**row) for row in result.mappings()]
        return Page(items=items, total=total, pagination=pagination)

    async def update(self, connection: StorageConnectionRecord) -> None:
        statement = (
            update(StorageConnectionORM)
            .where(
                StorageConnectionORM.id == connection.id,
                StorageConnectionORM.user_id == connection.user_id,
            )
            .values(status=connection.status)
            .returning(StorageConnectionORM.id)
        )

        if await self.session.scalar(statement) is None:
            raise LookupError(f"Подключение {connection.id} не найдено")

    async def delete(self, connection_id: UUID, *, user_id: UUID) -> None:
        statement = delete(StorageConnectionORM).where(
            StorageConnectionORM.id == connection_id,
            StorageConnectionORM.user_id == user_id,
        )
        await self.session.execute(statement)
