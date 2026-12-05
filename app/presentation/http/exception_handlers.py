from collections.abc import Mapping

from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from application.auth.exceptions.login import InvalidCredentialsError
from application.auth.exceptions.register_user import EmailAlreadyRegisteredError
from application.auth.exceptions.session import AuthenticationRequiredError
from application.cloud_storage.exceptions import (
    InvalidStorageAuthorizationAttemptError,
    InvalidStorageFilesCursorError,
    StorageAccessTokenExpiredError,
    StorageConnectionNotFoundError,
    StorageConnectionReauthRequiredError,
    StorageProviderPermissionsDeniedError,
    StorageProviderUnavailableError,
    StorageResourceAccessDeniedError,
    StorageResourceDownloadUnsupportedError,
    StorageResourceNotFoundError,
)
from domain.auth.exceptions import InvalidPasswordError
from domain.cloud_storage.exceptions import InvalidFileRefError
from domain.common.exceptions import AppError
from domain.user.exceptions import InvalidEmailError
from presentation.http.responses import ErrorBody, ErrorDetail, ErrorResponse


APP_ERRORS: dict[type[AppError], tuple[int, str]] = {
    InvalidEmailError: (status.HTTP_422_UNPROCESSABLE_CONTENT, "invalid_email"),
    InvalidFileRefError: (status.HTTP_422_UNPROCESSABLE_CONTENT, "invalid_file_ref"),
    InvalidPasswordError: (status.HTTP_422_UNPROCESSABLE_CONTENT, "invalid_password"),
    EmailAlreadyRegisteredError: (status.HTTP_409_CONFLICT, "email_already_registered"),
    InvalidCredentialsError: (status.HTTP_401_UNAUTHORIZED, "invalid_credentials"),
    AuthenticationRequiredError: (status.HTTP_401_UNAUTHORIZED, "authentication_required"),
    InvalidStorageAuthorizationAttemptError: (
        status.HTTP_400_BAD_REQUEST,
        "invalid_storage_authorization_attempt",
    ),
    StorageProviderPermissionsDeniedError: (
        status.HTTP_403_FORBIDDEN,
        "storage_provider_permissions_denied",
    ),
    StorageConnectionNotFoundError: (status.HTTP_404_NOT_FOUND, "storage_connection_not_found"),
    StorageResourceNotFoundError: (status.HTTP_404_NOT_FOUND, "storage_resource_not_found"),
    StorageResourceAccessDeniedError: (
        status.HTTP_403_FORBIDDEN,
        "storage_resource_access_denied",
    ),
    InvalidStorageFilesCursorError: (
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "invalid_storage_files_cursor",
    ),
    StorageConnectionReauthRequiredError: (
        status.HTTP_409_CONFLICT,
        "storage_connection_reauth_required",
    ),
    StorageAccessTokenExpiredError: (status.HTTP_409_CONFLICT, "storage_access_token_expired"),
    StorageResourceDownloadUnsupportedError: (
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "storage_resource_download_unsupported",
    ),
    StorageProviderUnavailableError: (status.HTTP_503_SERVICE_UNAVAILABLE, "storage_provider_unavailable"),
}
HTTP_ERROR_CODES = {
    status.HTTP_400_BAD_REQUEST: "bad_request",
    status.HTTP_401_UNAUTHORIZED: "authentication_required",
    status.HTTP_403_FORBIDDEN: "forbidden",
    status.HTTP_404_NOT_FOUND: "not_found",
    status.HTTP_405_METHOD_NOT_ALLOWED: "method_not_allowed",
    status.HTTP_409_CONFLICT: "conflict",
    status.HTTP_422_UNPROCESSABLE_CONTENT: "validation_error",
    status.HTTP_500_INTERNAL_SERVER_ERROR: "internal_error",
    status.HTTP_503_SERVICE_UNAVAILABLE: "service_unavailable",
}
VALIDATION_MESSAGES = {
    "missing": "Обязательное поле",
    "json_invalid": "Некорректный JSON",
    "string_type": "Ожидается строка",
    "uuid_parsing": "Некорректный UUID",
    "enum": "Недопустимое значение",
}
INTERNAL_ERROR_MESSAGE = "Внутренняя ошибка сервера"


def setup_exception_handlers(app: FastAPI) -> None:
    def register(error_type: type[AppError], status_code: int, code: str) -> None:
        @app.exception_handler(error_type)
        async def handler(_request: Request, exc: AppError) -> JSONResponse:
            return _error_response(status_code, code, exc.title)

    for error_type, (status_code, code) in APP_ERRORS.items():
        register(error_type, status_code, code)

    app.add_exception_handler(RequestValidationError, _validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, _http_error_handler)
    app.add_exception_handler(Exception, _unexpected_error_handler)


def _error_response(
    status_code: int,
    code: str,
    message: str,
    *,
    details: list[ErrorDetail] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(
        error=ErrorBody(code=code, message=message, details=details or []),
    )
    return JSONResponse(body.model_dump(mode="json"), status_code=status_code, headers=headers)


async def _validation_error_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    details = [
        ErrorDetail(
            path=list(error["loc"]),
            message=VALIDATION_MESSAGES.get(error["type"], "Некорректное значение"),
        )
        for error in exc.errors()
    ]
    return _error_response(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "validation_error",
        "Проверьте параметры запроса",
        details=details,
    )


async def _http_error_handler(request: Request, exc: StarletteHTTPException) -> Response:
    if exc.status_code < 400:
        return await http_exception_handler(request, exc)

    message = (
        exc.detail
        if exc.status_code < 500 and isinstance(exc.detail, str)
        else "Не удалось выполнить запрос"
    )
    if exc.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        message = INTERNAL_ERROR_MESSAGE

    return _error_response(
        exc.status_code,
        HTTP_ERROR_CODES.get(exc.status_code, f"http_{exc.status_code}"),
        message,
        headers=exc.headers,
    )


async def _unexpected_error_handler(_request: Request, _exc: Exception) -> JSONResponse:
    return _error_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "internal_error",
        INTERNAL_ERROR_MESSAGE,
    )
