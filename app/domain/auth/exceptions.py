from dataclasses import dataclass

from domain.common.exceptions import DomainError


@dataclass(eq=False)
class InvalidPasswordError(DomainError):
    reason: str

    @property
    def title(self) -> str:
        return self.reason


class InvalidPasswordHashError(DomainError):
    title = "Хеш пароля должен быть непустой строкой"
