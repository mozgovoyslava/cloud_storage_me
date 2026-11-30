from dataclasses import dataclass
from uuid import UUID

from domain.common.event import Event
from domain.user.value_objects import Email


@dataclass(frozen=True)
class UserRegistered(Event):
    user_id: UUID
    email: Email


@dataclass(frozen=True)
class UserEmailVerified(Event):
    user_id: UUID
    email: Email