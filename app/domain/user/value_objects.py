from dataclasses import dataclass

from domain.common.value_object import ValueObject
from domain.user.constants import EMAIL_PATTERN
from domain.user.exceptions import InvalidEmailError


@dataclass(frozen=True)
class Email(ValueObject[str]):
    def _validate(self) -> None:
        if not isinstance(self.value, str):
            raise InvalidEmailError()

        if EMAIL_PATTERN.fullmatch(self.value) is None:
            raise InvalidEmailError()