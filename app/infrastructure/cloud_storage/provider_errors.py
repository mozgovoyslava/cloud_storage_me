from collections.abc import Iterator
from contextlib import contextmanager
from json import JSONDecodeError

from authlib.integrations.base_client.errors import OAuthError
from httpx2 import HTTPError, HTTPStatusError, RequestError
from pydantic import ValidationError

from application.cloud_storage.exceptions import (
    InvalidStorageAuthorizationAttemptError,
    InvalidStorageFilesCursorError,
    StorageConnectionReauthRequiredError,
    StorageProviderPermissionsDeniedError,
    StorageProviderUnavailableError,
    StorageResourceAccessDeniedError,
    StorageResourceNotFoundError,
)
from domain.cloud_storage.exceptions import InvalidFileRefError


@contextmanager
def file_provider_errors(*, has_cursor: bool = False) -> Iterator[None]:
    try:
        yield
    except HTTPStatusError as exc:
        match exc.response.status_code:
            case 400 if has_cursor:
                raise InvalidStorageFilesCursorError() from exc
            case 400:
                raise InvalidFileRefError() from exc
            case 401:
                raise StorageConnectionReauthRequiredError() from exc
            case 403:
                raise StorageResourceAccessDeniedError() from exc
            case 404:
                raise StorageResourceNotFoundError() from exc
            case _:
                raise StorageProviderUnavailableError() from exc
    except (RequestError, ValidationError) as exc:
        raise StorageProviderUnavailableError() from exc


@contextmanager
def oauth_provider_errors() -> Iterator[None]:
    try:
        yield
    except OAuthError as exc:
        if exc.error == "invalid_grant":
            raise InvalidStorageAuthorizationAttemptError() from exc
        if exc.error in {"access_denied", "insufficient_scope"}:
            raise StorageProviderPermissionsDeniedError() from exc
        raise StorageProviderUnavailableError() from exc
    except (HTTPError, JSONDecodeError) as exc:
        raise StorageProviderUnavailableError() from exc
