from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BaseQuery[Result]:
    """Запрос с результатом типа Result."""


class QueryHandler[Q: BaseQuery[Any], Result](ABC):
    @abstractmethod
    async def handle(self, query: Q) -> Result:
        ...