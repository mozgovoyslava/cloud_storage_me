from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime, UTC
from uuid import UUID, uuid7


@dataclass(frozen=True)
class Event(ABC):
    event_id: UUID = field(init=False, kw_only=True, default_factory=uuid7)
    event_timestamp: datetime = field(init=False, kw_only=True, default_factory= lambda: datetime.now(UTC))