from domain.common.exceptions import DomainError


class InvalidExternalAccountIdError(DomainError):
    title = "Идентификатор аккаунта провайдера должен быть непустой строкой"


class InvalidStorageCredentialsError(DomainError):
    title = "Некорректные данные авторизации облачного аккаунта"


class StorageConnectionAccountMismatchError(DomainError):
    title = "Для повторной авторизации выберите ранее подключённый аккаунт"