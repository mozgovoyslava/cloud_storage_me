from domain.common.exceptions import DomainError

class InvalidPasswordHashError(DomainError):
    @property
    def title(self) -> str:
        return "Хеш пароля должен быть непустой строкой"