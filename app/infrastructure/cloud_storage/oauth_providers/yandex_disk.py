from dataclasses import dataclass
from datetime import UTC, datetime

from application.cloud_storage.exceptions import (
    StorageProviderPermissionsDeniedError,
    StorageProviderUnavailableError,
)
from application.cloud_storage.interfaces.storage_oauth_provider import (
    StorageAuthorizationResult,
)
from infrastructure.cloud_storage.interfaces.cloud_provider_client import CloudProviderClient
from infrastructure.cloud_storage.provider_errors import oauth_provider_errors


AUTHORIZATION_URL = "https://oauth.yandex.ru/authorize"
TOKEN_URL = "https://oauth.yandex.ru/token"
USERINFO_URL = "https://login.yandex.ru/info"


@dataclass(frozen=True, kw_only=True)
class YandexDiskProvider:
    client: CloudProviderClient
    disk_scope: str

    async def build_authorization_url(
        self,
        *,
        state: str,
        code_verifier: str,
    ) -> str:
        async with self.client.open_oauth(scope=self.disk_scope) as client:
            url, _ = client.create_authorization_url(
                AUTHORIZATION_URL,
                state=state,
                code_verifier=code_verifier,
                force_confirm="yes",
            )
            return url

    async def complete_authorization(
        self,
        *,
        code: str,
        code_verifier: str,
    ) -> StorageAuthorizationResult:
        with oauth_provider_errors():
            async with self.client.open_oauth(scope=self.disk_scope) as client:
                token = await client.fetch_token(
                    TOKEN_URL,
                    grant_type="authorization_code",
                    code=code,
                    code_verifier=code_verifier,
                )

        granted_scope = token.get("scope")
        if granted_scope is not None and not set(self.disk_scope.split()).issubset(
            granted_scope.split(),
        ):
            raise StorageProviderPermissionsDeniedError()

        access_token = token["access_token"]
        with oauth_provider_errors():
            async with self.client.open_http(access_token=access_token) as client:
                response = await client.get(USERINFO_URL, params={"format": "json"})
                response.raise_for_status()
                account_id = response.json().get("id")

        if not isinstance(account_id, str) or not account_id.strip():
            raise StorageProviderUnavailableError()

        return StorageAuthorizationResult(
            external_account_id=account_id,
            access_token=access_token,
            refresh_token=token.get("refresh_token"),
            expires_at=datetime.fromtimestamp(token["expires_at"], tz=UTC),
        )
