from application.common.exceptions.base import ApplicationError


class StorageConnectionNotFoundError(ApplicationError):
    title = "Подключение к облаку не найдено"


class StorageConnectionAlreadyExistsError(ApplicationError):
    title = "Этот облачный аккаунт уже подключён"


class StorageConnectionReauthRequiredError(ApplicationError):
    title = "Требуется повторная авторизация подключения к облаку"


class StorageAccessTokenExpiredError(ApplicationError):
    title = "Срок действия токена доступа к облаку истёк"


class StorageProviderUnavailableError(ApplicationError):
    title = "Провайдер облачного хранилища недоступен"


class StorageProviderPermissionsDeniedError(ApplicationError):
    title = "Подтвердите запрошенные разрешения на доступ к облаку и повторите подключение"


class InvalidStorageAuthorizationAttemptError(ApplicationError):
    title = "Попытка подключения недействительна или истекла"
