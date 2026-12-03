from enum import StrEnum


class ProviderType(StrEnum):
    GOOGLE = "google"
    YANDEX = "yandex"


class ConnectionStatus(StrEnum):
    ACTIVE = "active"
    REAUTH_REQUIRED = "reauth_required"


class FileKind(StrEnum):
    FILE = "file"
    FOLDER = "folder"
