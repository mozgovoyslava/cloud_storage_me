from dataclasses import dataclass, field

from domain.auth.exceptions import InvalidPasswordHashError
from domain.common.value_object import ValueObject





@dataclass(frozen=True)
class PasswordHash(ValueObject[str]):
    value: str = field(repr=False)

    def _validate(self) -> None:
        if not isinstance(self.value, str) or not self.value.strip():
            raise InvalidPasswordHashError()