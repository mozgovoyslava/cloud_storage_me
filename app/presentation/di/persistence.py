from collections.abc import AsyncIterator

from dishka import Provider, Scope, provide

from application.interfaces.uow import UnitOfWork
from infrastructure.postgresql.postgres_db import PostgresDB, init_postgres
from infrastructure.postgresql.uow import PostgresUoW


class PersistenceProvider(Provider):
    def __init__(self, db_url: str) -> None:
        super().__init__()
        self._db_url = db_url

    @provide(scope=Scope.APP)
    async def postgres(self) -> AsyncIterator[PostgresDB]:
        async with init_postgres(self._db_url) as db:
            yield db

    @provide(scope=Scope.REQUEST)
    def uow(self, db: PostgresDB) -> UnitOfWork:
        return PostgresUoW(session_factory=db.session_factory)