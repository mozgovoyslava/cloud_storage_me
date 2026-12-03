from dataclasses import dataclass, field
from datetime import UTC, datetime

from authlib.integrations.httpx_client import AsyncOAuth2Client

from application.storage_connection.interfaces.storage_oauth_provider import (
    StorageAuthorizationResult,
)


AUTHORIZATION_URL = "https://oauth.yandex.ru/authorize"
TOKEN_URL = "https://oauth.yandex.ru/token"
USERINFO_URL = "https://login.yandex.ru/info"


@dataclass(frozen=True, kw_only=True)
class YandexDiskProvider:
    client_id: str
    client_secret: str = field(repr=False)
    redirect_uri: str
    disk_scope: str

    async def build_authorization_url(
        self,
        *,
        state: str,
        code_verifier: str,
    ) -> str:
        async with self._client() as client:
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
        async with self._client() as client:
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
                raise ValueError("Яндекс не предоставил запрошенный доступ к Диску")

            access_token = token["access_token"]
            response = await client.request(
                "GET",
                USERINFO_URL,
                params={"format": "json"},
                headers={"Authorization": f"OAuth {access_token}"},
                withhold_token=True,
            )
            response.raise_for_status()
            account_id = response.json().get("id")

            if not isinstance(account_id, str) or not account_id.strip():
                raise ValueError("Яндекс не вернул идентификатор аккаунта")

            return StorageAuthorizationResult(
                external_account_id=account_id,
                access_token=access_token,
                refresh_token=token.get("refresh_token"),
                expires_at=datetime.fromtimestamp(token["expires_at"], tz=UTC),
            )

    def _client(self) -> AsyncOAuth2Client:
        return AsyncOAuth2Client(
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=self.redirect_uri,
            scope=self.disk_scope,
            code_challenge_method="S256",
            token_endpoint_auth_method="client_secret_post",
            timeout=10.0,
        )