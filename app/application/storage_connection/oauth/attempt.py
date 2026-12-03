from dataclasses import dataclass, field
from datetime import datetime, timedelta
from hmac import compare_digest
from secrets import token_urlsafe
from uuid import UUID

from application.storage_connection.exceptions import (
    InvalidStorageAuthorizationAttemptError,
)
from domain.storage_connection.enums import ProviderType


AUTHORIZATION_ATTEMPT_LIFETIME = timedelta(minutes=10)


@dataclass(frozen=True, kw_only=True)
class StorageAuthorizationAttempt:
    user_id: UUID
    provider: ProviderType
    session_token_hash: str = field(repr=False)
    state: str = field(repr=False)
    code_verifier: str = field(repr=False)
    expires_at: datetime
    connection_id: UUID | None = None

    @classmethod
    def create(
        cls,
        *,
        user_id: UUID,
        provider: ProviderType,
        session_token_hash: str,
        now: datetime,
        connection_id: UUID | None = None,
    ) -> "StorageAuthorizationAttempt":
        return cls(
            user_id=user_id,
            provider=provider,
            session_token_hash=session_token_hash,
            state=token_urlsafe(32),
            code_verifier=token_urlsafe(32),
            expires_at=now + AUTHORIZATION_ATTEMPT_LIFETIME,
            connection_id=connection_id,
        )

    def validate_callback(
        self,
        *,
        user_id: UUID,
        provider: ProviderType,
        session_token_hash: str,
        state: str,
        now: datetime,
    ) -> None:
        if (
            user_id != self.user_id
            or provider != self.provider
            or now >= self.expires_at
            or not compare_digest(state.encode(), self.state.encode())
            or not compare_digest(
                session_token_hash.encode(),
                self.session_token_hash.encode(),
            )
        ):
            raise InvalidStorageAuthorizationAttemptError()