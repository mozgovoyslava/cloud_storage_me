from application.common.exceptions.base import ApplicationError


class StorageConnectionNotFoundError(ApplicationError):
    title = "Подключение к облаку не найдено"


class StorageProviderUnavailableError(ApplicationError):
    title = "Провайдер облачного хранилища недоступен"


class InvalidStorageAuthorizationAttemptError(ApplicationError):
    title = "Попытка подключения недействительна или истекла"