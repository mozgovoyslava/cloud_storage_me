from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, kw_only=True)
class StorageAuthorizationResult:
    external_account_id: str
    access_token: str = field(repr=False)
    refresh_token: str | None = field(repr=False)
    expires_at: datetime


class StorageOAuthProvider(Protocol):
    async def build_authorization_url(
        self,
        *,
        state: str,
        code_verifier: str,
    ) -> str:
        ...

    async def complete_authorization(
        self,
        *,
        code: str,
        code_verifier: str,
    ) -> StorageAuthorizationResult:
        ...