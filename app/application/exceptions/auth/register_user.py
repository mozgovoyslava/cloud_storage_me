from application.exceptions.base import ApplicationError


class EmailAlreadyRegisteredError(ApplicationError):
    @property
    def title(self) -> str:
        return "Пользователь с таким email уже существует"
