from dataclasses import dataclass, field

from authlib.integrations.httpx_client import AsyncOAuth2Client
from httpx2 import AsyncClient


@dataclass(frozen=True, kw_only=True)
class GoogleDriveClient:
    client_id: str
    client_secret: str = field(repr=False)
    redirect_uri: str
    timeout: float = 10.0

    def open_http(self, *, access_token: str) -> AsyncClient:
        return AsyncClient(
            base_url="https://www.googleapis.com/drive/v3",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=self.timeout,
        )

    def open_oauth(self, *, scope: str) -> AsyncOAuth2Client:
        return AsyncOAuth2Client(
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=self.redirect_uri,
            scope=scope,
            code_challenge_method="S256",
            token_endpoint_auth_method="client_secret_post",
            timeout=self.timeout,
        )
