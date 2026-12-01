from application.exceptions.base import ApplicationError


class InvalidCredentialsError(ApplicationError):
    title = "Неверный email или пароль"
