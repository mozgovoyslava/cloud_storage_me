from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, Request, Response, status
from pydantic import TypeAdapter, ValidationError

from application.storage_connection.exceptions import InvalidStorageAuthorizationAttemptError
from application.storage_connection.oauth.attempt import (
    AUTHORIZATION_ATTEMPT_LIFETIME,
    StorageAuthorizationAttempt,
)
from domain.storage_connection.enums import ProviderType
from presentation.config import Config


COOKIE_PATH = "/api/v1"
COOKIE_MAX_AGE = int(AUTHORIZATION_ATTEMPT_LIFETIME.total_seconds())
attempt_adapter = TypeAdapter(StorageAuthorizationAttempt)


def _cookie_name(provider: ProviderType) -> str:
    return f"storage_oauth_attempt_{provider.value}"


def _cipher(config: Config) -> Fernet:
    secret = config.storage_oauth_attempt_key
    try:
        return Fernet(secret.get_secret_value() if secret is not None else "")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Подключение облачных хранилищ не настроено",
        ) from None


def set_oauth_attempt_cookie(
    response: Response,
    attempt: StorageAuthorizationAttempt,
    config: Config,
) -> None:
    token = _cipher(config).encrypt(attempt_adapter.dump_json(attempt)).decode("ascii")
    response.set_cookie(
        key=_cookie_name(attempt.provider),
        value=token,
        max_age=COOKIE_MAX_AGE,
        path=COOKIE_PATH,
        secure=config.session_cookie_secure,
        httponly=True,
        samesite="lax",
    )


def read_oauth_attempt_cookie(
    request: Request,
    provider: ProviderType,
    config: Config,
) -> StorageAuthorizationAttempt:
    token = request.cookies.get(_cookie_name(provider))
    if not token:
        raise InvalidStorageAuthorizationAttemptError()

    cipher = _cipher(config)
    try:
        payload = cipher.decrypt(token, ttl=COOKIE_MAX_AGE)
        return attempt_adapter.validate_json(payload)
    except (InvalidToken, ValidationError):
        raise InvalidStorageAuthorizationAttemptError() from None


def delete_oauth_attempt_cookie(
    response: Response,
    provider: ProviderType,
    config: Config,
) -> None:
    response.delete_cookie(
        key=_cookie_name(provider),
        path=COOKIE_PATH,
        secure=config.session_cookie_secure,
        httponly=True,
        samesite="lax",
    )
