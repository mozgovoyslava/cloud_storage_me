from domain.common.exceptions import DomainError


class InvalidExternalAccountIdError(DomainError):
    title = "Идентификатор аккаунта провайдера должен быть непустой строкой"


class InvalidStorageCredentialsError(DomainError):
    title = "Некорректные данные авторизации облачного аккаунта"


class StorageConnectionAccountMismatchError(DomainError):
    title = "Для повторной авторизации выберите ранее подключённый аккаунт"


class InvalidFileRefError(DomainError):
    title = "Адрес файла или папки должен быть непустой строкой"


class InvalidFileNameError(DomainError):
    title = "Имя файла или папки должно быть непустой строкой"


class InvalidFileSizeError(DomainError):
    title = "Размер файла должен быть целым неотрицательным числом байт"
