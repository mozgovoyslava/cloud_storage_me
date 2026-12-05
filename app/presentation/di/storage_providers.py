from collections.abc import Mapping

from dishka import Provider, Scope, provide
from pydantic import SecretStr

from application.cloud_storage.interfaces.storage_file_provider import StorageFileProvider
from application.cloud_storage.interfaces.storage_oauth_provider import (
    StorageOAuthProvider,
)
from domain.cloud_storage.enums import ProviderType
from infrastructure.cloud_storage.clients.google_drive import GoogleDriveClient
from infrastructure.cloud_storage.clients.yandex_disk import YandexDiskClient
from infrastructure.cloud_storage.oauth_providers.google_drive import GoogleDriveProvider
from infrastructure.cloud_storage.oauth_providers.yandex_disk import YandexDiskProvider
from infrastructure.cloud_storage.storage_file_providers.google_drive.provider import (
    GoogleDriveFileProvider,
)
from infrastructure.cloud_storage.storage_file_providers.yandex_disk.provider import (
    YandexDiskFileProvider,
)
from presentation.config import Config


def _configured_value(value: str | SecretStr | None) -> str | None:
    if isinstance(value, SecretStr):
        value = value.get_secret_value()

    return value if value and value.strip() else None


class StorageProvidersProvider(Provider):
    scope = Scope.APP

    @provide
    def google_drive_client(self, config: Config) -> GoogleDriveClient | None:
        client_id = _configured_value(config.google_client_id)
        client_secret = _configured_value(config.google_client_secret)
        redirect_uri = _configured_value(config.google_redirect_uri)
        if not client_id or not client_secret or not redirect_uri:
            return None

        return GoogleDriveClient(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
        )

    @provide
    def yandex_disk_client(self, config: Config) -> YandexDiskClient | None:
        client_id = _configured_value(config.yandex_client_id)
        client_secret = _configured_value(config.yandex_client_secret)
        redirect_uri = _configured_value(config.yandex_redirect_uri)
        if not client_id or not client_secret or not redirect_uri:
            return None

        return YandexDiskClient(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
        )

    @provide
    def oauth_providers(
        self,
        config: Config,
        google_client: GoogleDriveClient | None,
        yandex_client: YandexDiskClient | None,
    ) -> Mapping[ProviderType, StorageOAuthProvider]:
        providers: dict[ProviderType, StorageOAuthProvider] = {}

        google_scope = _configured_value(config.google_drive_scope)

        if google_client is not None and google_scope:
            providers[ProviderType.GOOGLE] = GoogleDriveProvider(
                client=google_client,
                drive_scope=google_scope,
            )

        yandex_scope = _configured_value(config.yandex_disk_scope)

        if yandex_client is not None and yandex_scope:
            providers[ProviderType.YANDEX] = YandexDiskProvider(
                client=yandex_client,
                disk_scope=yandex_scope,
            )

        return providers

    @provide
    def file_providers(
        self,
        google_client: GoogleDriveClient | None,
        yandex_client: YandexDiskClient | None,
    ) -> Mapping[ProviderType, StorageFileProvider]:
        providers: dict[ProviderType, StorageFileProvider] = {}
        if google_client is not None:
            providers[ProviderType.GOOGLE] = GoogleDriveFileProvider(client=google_client)

        if yandex_client is not None:
            providers[ProviderType.YANDEX] = YandexDiskFileProvider(client=yandex_client)

        return providers
