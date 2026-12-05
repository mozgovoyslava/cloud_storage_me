from application.common.exceptions.base import ApplicationError


class StorageConnectionNotFoundError(ApplicationError):
    title = "Подключение к облаку не найдено"


class StorageConnectionReauthRequiredError(ApplicationError):
    title = "Требуется повторная авторизация подключения к облаку"


class StorageAccessTokenExpiredError(ApplicationError):
    title = "Срок действия токена доступа к облаку истёк"


class StorageResourceDownloadUnsupportedError(ApplicationError):
    title = "Ресурс нельзя скачать в исходном виде"


class StorageResourceNotFoundError(ApplicationError):
    title = "Файл или папка в облаке не найдены"


class StorageResourceAccessDeniedError(ApplicationError):
    title = "Облако не разрешило доступ к этому ресурсу"


class InvalidStorageFilesCursorError(ApplicationError):
    title = "Курсор списка файлов недействителен"


class StorageProviderUnavailableError(ApplicationError):
    title = "Провайдер облачного хранилища недоступен"


class StorageProviderPermissionsDeniedError(ApplicationError):
    title = "Подтвердите запрошенные разрешения на доступ к облаку и повторите подключение"


class InvalidStorageAuthorizationAttemptError(ApplicationError):
    title = "Попытка подключения недействительна или истекла"
