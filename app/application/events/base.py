from abc import ABC, abstractmethod

from domain.common.event import Event


class EventHandler[E: Event](ABC):
    @abstractmethod
    async def handle(self, event: E) -> None:
        ...