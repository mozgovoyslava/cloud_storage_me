from datetime import UTC, datetime
from hashlib import sha256

from application.auth.exceptions.session import AuthenticationRequiredError
from domain.auth.entities.user_session import UserSession
from domain.auth.interfaces.user_session_repo import UserSessionRepo


def hash_session_token(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


async def require_active_session(
    token: str | None,
    sessions: UserSessionRepo,
) -> UserSession:
    if not token:
        raise AuthenticationRequiredError()

    session = await sessions.get_by_token_hash(hash_session_token(token))

    if session is None or not session.is_active(datetime.now(UTC)):
        raise AuthenticationRequiredError()

    return session