from datetime import datetime
from uuid import UUID

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from domain.storage_connection.enums import ConnectionStatus, ProviderType
from infrastructure.postgresql.tables.base import BaseORM


class StorageConnectionORM(BaseORM):
    __tablename__ = "storage_connections"
    __table_args__ = (
        UniqueConstraint("user_id", "provider", "external_account_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
    )
    provider: Mapped[ProviderType] = mapped_column(
        SQLEnum(
            ProviderType,
            values_callable=lambda enum_type: [member.value for member in enum_type],
            native_enum=False,
            create_constraint=True,
            name="ck_storage_connections_provider",
        ),
    )
    external_account_id: Mapped[str] = mapped_column(Text)
    status: Mapped[ConnectionStatus] = mapped_column(
        SQLEnum(
            ConnectionStatus,
            values_callable=lambda enum_type: [member.value for member in enum_type],
            native_enum=False,
            create_constraint=True,
            name="ck_storage_connections_status",
        ),
    )
    created_at: Mapped[datetime]

    encrypted_access_token: Mapped[str] = mapped_column(Text)
    encrypted_refresh_token: Mapped[str | None] = mapped_column(Text)
    access_token_expires_at: Mapped[datetime]
