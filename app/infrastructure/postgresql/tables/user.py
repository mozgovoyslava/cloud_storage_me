from datetime import datetime
from uuid import UUID

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgresql.tables.base import BaseORM


class UserORM(BaseORM):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True)

    created_at: Mapped[datetime]
    email_verified_at: Mapped[datetime | None]