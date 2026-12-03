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
            hide_parameters=True,
        )
        self.session_factory: async_sessionmaker[AsyncSession] = (
            async_sessionmaker(
                bind=self.engine,
                expire_on_commit=False,
            )
        )