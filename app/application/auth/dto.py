from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True, kw_only=True)
class LoginResult:
    session_token: str = field(repr=False)
    expires_at: datetime
