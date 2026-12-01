from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BaseCommand[Result]:
    """Команда с результатом типа Result."""


class CommandHandler[C: BaseCommand[Any], Result](ABC):
    @abstractmethod
    async def handle(self, command: C) -> Result:
        ...