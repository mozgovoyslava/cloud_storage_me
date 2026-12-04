from contextlib import AbstractAsyncContextManager
from typing import Protocol

from authlib.integrations.httpx_client import AsyncOAuth2Client
from httpx2 import AsyncClient


class CloudProviderClient(Protocol):
    def open_http(
        self,
        *,
        access_token: str,
    ) -> AbstractAsyncContextManager[AsyncClient]:
        ...

    def open_oauth(
        self,
        *,
        scope: str,
    ) -> AbstractAsyncContextManager[AsyncOAuth2Client]:
        ...
