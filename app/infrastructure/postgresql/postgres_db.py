from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


class PostgresDB:
    def __init__(self, db_url: str, echo: bool = False) -> None:
        self.engine: AsyncEngine = create_async_engine(
            db_url,
            echo=echo,
        )

        self.session_factory: async_sessionmaker[AsyncSession] = (
            async_sessionmaker(
                bind=self.engine,
                expire_on_commit=False,
            )
        )


@asynccontextmanager
async def init_postgres(
    db_url: str,
    echo: bool = False,
) -> AsyncIterator[PostgresDB]:
    db = PostgresDB(db_url, echo=echo)

    try:
        yield db
    finally:
        await db.engine.dispose()