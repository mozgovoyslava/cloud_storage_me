from dataclasses import dataclass, field
from datetime import datetime

from domain.common.value_object import ValueObject
from domain.storage_connection.exceptions import InvalidStorageCredentialsError


@dataclass(frozen=True, kw_only=True)
class StorageCredentialsData:
    access_token: str = field(repr=False)
    expires_at: datetime
    refresh_token: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class StorageCredentials(ValueObject[StorageCredentialsData]):
    value: StorageCredentialsData = field(repr=False)

    def _validate(self) -> None:
        data = self.value
        if not isinstance(data, StorageCredentialsData):
            raise InvalidStorageCredentialsError()

        if not isinstance(data.access_token, str) or not data.access_token.strip():
            raise InvalidStorageCredentialsError()

        refresh_token = data.refresh_token
        if refresh_token is not None and (
            not isinstance(refresh_token, str) or not refresh_token.strip()
        ):
            raise InvalidStorageCredentialsError()

        if (
            not isinstance(data.expires_at, datetime)
            or data.expires_at.utcoffset() is None
        ):
            raise InvalidStorageCredentialsError()