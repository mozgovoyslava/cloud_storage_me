from application.exceptions.base import ApplicationError


class InvalidCredentialsError(ApplicationError):
    @property
    def title(self) -> str:
        return "Неверный email или пароль"