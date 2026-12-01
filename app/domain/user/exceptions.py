from domain.common.exceptions import DomainError


class InvalidEmailError(DomainError):
    @property
    def title(self) -> str:
        return "Некорректный адрес электронной почты"
