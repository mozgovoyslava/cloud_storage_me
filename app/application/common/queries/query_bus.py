from typing import Any

from application.common.queries.base import BaseQuery, QueryHandler


class QueryBus:
    def __init__(self) -> None:
        self._handlers: dict[
            type[BaseQuery[Any]],
            QueryHandler[Any, Any],
        ] = {}

    def register[Q: BaseQuery[Any], Result](
        self,
        query_type: type[Q],
        handler: QueryHandler[Q, Result],
    ) -> None:
        if query_type in self._handlers:
            raise ValueError(
                f"Обработчик запроса {query_type.__name__} уже зарегистрирован"
            )

        self._handlers[query_type] = handler

    async def ask[Result](self, query: BaseQuery[Result]) -> Result:
        query_type = type(query)
        handler = self._handlers.get(query_type)

        if handler is None:
            raise LookupError(
                f"Обработчик запроса {query_type.__name__} не зарегистрирован"
            )

        result: Result = await handler.handle(query)
        return result