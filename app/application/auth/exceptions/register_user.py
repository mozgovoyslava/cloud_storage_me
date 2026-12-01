from application.common.exceptions.base import ApplicationError


class EmailAlreadyRegisteredError(ApplicationError):
    title = "Пользователь с таким email уже существует"
