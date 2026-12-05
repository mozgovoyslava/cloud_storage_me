from hashlib import sha256

from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, Request, Response, status
from pydantic import TypeAdapter, ValidationError

from application.cloud_storage.exceptions import InvalidStorageAuthorizationAttemptError
from application.cloud_storage.oauth_attempt import (
    AUTHORIZATION_ATTEMPT_LIFETIME,
    StorageAuthorizationAttempt,
)
from domain.cloud_storage.enums import ProviderType
from presentation.config import Config


COOKIE_PATH = "/api/v1"
COOKIE_MAX_AGE = int(AUTHORIZATION_ATTEMPT_LIFETIME.total_seconds())
attempt_adapter = TypeAdapter(StorageAuthorizationAttempt)


def _cookie_name(provider: ProviderType, state: str | None = None) -> str:
    prefix = f"storage_oauth_attempt_{provider.value}"
    if state is None:
        return prefix

    return f"{prefix}_{sha256(state.encode('utf-8')).hexdigest()}"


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
    token = _cipher(config).encrypt(attempt_adapter.dump_json(attempt, exclude_none=True)).decode("ascii")
    response.set_cookie(
        key=_cookie_name(attempt.provider, attempt.state),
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
    *,
    state: str,
) -> tuple[StorageAuthorizationAttempt, str]:
    cookie_name = _cookie_name(provider, state)
    token = request.cookies.get(cookie_name)
    if token is None:
        # Попытки, выданные до смены формата, ещё действуют до своего TTL.
        cookie_name = _cookie_name(provider)
        token = request.cookies.get(cookie_name)
    if not token:
        raise InvalidStorageAuthorizationAttemptError()

    cipher = _cipher(config)
    try:
        payload = cipher.decrypt(token, ttl=COOKIE_MAX_AGE)
        return attempt_adapter.validate_json(payload), cookie_name
    except (InvalidToken, ValidationError):
        raise InvalidStorageAuthorizationAttemptError() from None


def delete_oauth_attempt_cookie(
    response: Response,
    cookie_name: str,
    config: Config,
) -> None:
    response.delete_cookie(
        key=cookie_name,
        path=COOKIE_PATH,
        secure=config.session_cookie_secure,
        httponly=True,
        samesite="lax",
    )
