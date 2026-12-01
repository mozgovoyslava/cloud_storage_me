from collections import defaultdict
from typing import Any

from application.common.events.base import EventHandler
from domain.common.event import Event


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[
            type[Event],
            list[EventHandler[Any]],
        ] = defaultdict(list)

    def register[E: Event](
        self,
        event_type: type[E],
        handler: EventHandler[E],
    ) -> None:
        self._handlers[event_type].append(handler)

    async def publish(self, event: Event) -> None:
        for handler in self._handlers.get(type(event), ()):
            await handler.handle(event)