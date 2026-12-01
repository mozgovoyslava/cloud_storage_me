from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide

from application.interfaces.uow import UnitOfWork
from infrastructure.postgresql.postgres_db import PostgresDB, init_postgres
from infrastructure.postgresql.uow import PostgresUoW
from presentation.config import Config


class PersistenceProvider(Provider):
    @provide(scope=Scope.APP)
    async def postgres(self, config: Config) -> AsyncIterator[PostgresDB]:
        async with init_postgres(config.database_url) as db:
            yield db

    @provide(scope=Scope.REQUEST)
    def uow(self, db: PostgresDB) -> UnitOfWork:
        return PostgresUoW(session_factory=db.session_factory)