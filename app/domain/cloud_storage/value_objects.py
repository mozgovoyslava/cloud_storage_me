from dataclasses import dataclass, field
from datetime import datetime

from domain.cloud_storage.exceptions import (
    InvalidFileNameError,
    InvalidFileRefError,
    InvalidFileSizeError,
    InvalidStorageCredentialsError,
)
from domain.common.value_object import ValueObject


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


@dataclass(frozen=True)
class FileRef(ValueObject[str]):
    def _validate(self) -> None:
        if not isinstance(self.value, str) or not self.value.strip():
            raise InvalidFileRefError()


@dataclass(frozen=True)
class FileName(ValueObject[str]):
    def _validate(self) -> None:
        if not isinstance(self.value, str) or not self.value:
            raise InvalidFileNameError()


@dataclass(frozen=True)
class FileSize(ValueObject[int]):
    def _validate(self) -> None:
        if type(self.value) is not int or self.value < 0:
            raise InvalidFileSizeError()
