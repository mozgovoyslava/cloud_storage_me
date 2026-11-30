from dataclasses import dataclass, field
from uuid import UUID

from domain.auth.value_objects import PasswordHash
from domain.common.entity import Entity


@dataclass
class PasswordCredential(Entity):
    user_id: UUID
    password_hash: PasswordHash = field(repr=False)
