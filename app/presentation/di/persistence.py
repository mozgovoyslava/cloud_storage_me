from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide

from application.common.interfaces.uow import UnitOfWork
from infrastructure.postgresql.postgres_db import PostgresDB
from infrastructure.postgresql.uow import PostgresUoW
from presentation.config import Config


class PersistenceProvider(Provider):
    @provide(scope=Scope.APP)
    async def postgres(self, config: Config) -> AsyncIterator[PostgresDB]:
        db = PostgresDB(config.database_url)
        try:
            yield db
        finally:
            await db.engine.dispose()

    @provide(scope=Scope.REQUEST)
    def uow(self, db: PostgresDB) -> UnitOfWork:
        return PostgresUoW(session_factory=db.session_factory)
