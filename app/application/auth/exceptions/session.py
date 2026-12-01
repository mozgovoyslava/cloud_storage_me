from application.common.exceptions.base import ApplicationError


class AuthenticationRequiredError(ApplicationError):
    title = "Необходимо войти в аккаунт"