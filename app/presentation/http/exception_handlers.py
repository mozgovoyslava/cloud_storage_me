from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from application.exceptions.auth.login import InvalidCredentialsError
from application.exceptions.auth.register_user import EmailAlreadyRegisteredError
from domain.auth.exceptions import InvalidPasswordError
from domain.common.exceptions import AppError
from domain.user.exceptions import InvalidEmailError


def setup_exception_handlers(app: FastAPI) -> None:
    def register(error_type: type[AppError], status_code: int) -> None:
        @app.exception_handler(error_type)
        async def handler(_request: Request, exc: AppError) -> JSONResponse:
            return JSONResponse({"detail": exc.title}, status_code=status_code)

    register(InvalidEmailError, status.HTTP_422_UNPROCESSABLE_CONTENT)
    register(InvalidPasswordError, status.HTTP_422_UNPROCESSABLE_CONTENT)
    register(EmailAlreadyRegisteredError, status.HTTP_409_CONFLICT)
    register(InvalidCredentialsError, status.HTTP_401_UNAUTHORIZED)