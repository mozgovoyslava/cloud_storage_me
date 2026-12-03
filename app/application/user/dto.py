from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, kw_only=True)
class CurrentUser:
    id: UUID
    email: str
