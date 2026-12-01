from domain.common.exceptions import DomainError


class InvalidEmailError(DomainError):
    title = "Некорректный адрес электронной почты"
