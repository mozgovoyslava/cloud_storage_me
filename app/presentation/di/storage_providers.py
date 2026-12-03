from collections.abc import Mapping

from dishka import Provider, Scope, provide
from pydantic import SecretStr

from application.storage_connection.interfaces.storage_oauth_provider import (
    StorageOAuthProvider,
)
from domain.storage_connection.enums import ProviderType
from infrastructure.storage_providers.google_drive import GoogleDriveProvider
from infrastructure.storage_providers.yandex_disk import YandexDiskProvider
from presentation.config import Config


def _configured_value(value: str | SecretStr | None) -> str | None:
    if isinstance(value, SecretStr):
        value = value.get_secret_value()

    return value if value and value.strip() else None


class StorageProvidersProvider(Provider):
    @provide(scope=Scope.APP)
    def oauth_providers(
        self,
        config: Config,
    ) -> Mapping[ProviderType, StorageOAuthProvider]:
        providers: dict[ProviderType, StorageOAuthProvider] = {}

        google_id = _configured_value(config.google_client_id)
        google_secret = _configured_value(config.google_client_secret)
        google_redirect = _configured_value(config.google_redirect_uri)
        google_scope = _configured_value(config.google_drive_scope)

        if google_id and google_secret and google_redirect and google_scope:
            providers[ProviderType.GOOGLE] = GoogleDriveProvider(
                client_id=google_id,
                client_secret=google_secret,
                redirect_uri=google_redirect,
                drive_scope=google_scope,
            )

        yandex_id = _configured_value(config.yandex_client_id)
        yandex_secret = _configured_value(config.yandex_client_secret)
        yandex_redirect = _configured_value(config.yandex_redirect_uri)
        yandex_scope = _configured_value(config.yandex_disk_scope)

        if yandex_id and yandex_secret and yandex_redirect and yandex_scope:
            providers[ProviderType.YANDEX] = YandexDiskProvider(
                client_id=yandex_id,
                client_secret=yandex_secret,
                redirect_uri=yandex_redirect,
                disk_scope=yandex_scope,
            )

        return providers