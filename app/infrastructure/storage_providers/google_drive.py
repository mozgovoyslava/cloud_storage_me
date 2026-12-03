from dataclasses import dataclass, field
from datetime import UTC, datetime

from authlib.integrations.httpx_client import AsyncOAuth2Client

from application.storage_connection.exceptions import StorageProviderPermissionsDeniedError
from application.storage_connection.interfaces.storage_oauth_provider import (
    StorageAuthorizationResult,
)


AUTHORIZATION_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"


@dataclass(frozen=True, kw_only=True)
class GoogleDriveProvider:
    client_id: str
    client_secret: str = field(repr=False)
    redirect_uri: str
    drive_scope: str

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
                access_type="offline",
                prompt="consent",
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
            if granted_scope is not None and not set(self.drive_scope.split()).issubset(
                granted_scope.split(),
            ):
                raise StorageProviderPermissionsDeniedError()

            response = await client.get(USERINFO_URL)
            response.raise_for_status()
            account_id = response.json().get("sub")

            if not isinstance(account_id, str) or not account_id:
                raise ValueError("Google не вернул идентификатор аккаунта")

            return StorageAuthorizationResult(
                external_account_id=account_id,
                access_token=token["access_token"],
                refresh_token=token.get("refresh_token"),
                expires_at=datetime.fromtimestamp(token["expires_at"], tz=UTC),
            )

    def _client(self) -> AsyncOAuth2Client:
        return AsyncOAuth2Client(
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=self.redirect_uri,
            scope=f"openid {self.drive_scope}",
            code_challenge_method="S256",
            token_endpoint_auth_method="client_secret_post",
            timeout=10.0,
        )
