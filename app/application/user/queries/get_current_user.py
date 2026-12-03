from dataclasses import dataclass, field

from application.auth.exceptions.session import AuthenticationRequiredError
from application.auth.session import require_active_session
from application.common.interfaces.uow import UnitOfWork
from application.common.queries.base import BaseQuery, QueryHandler
from application.user.dto import CurrentUser


@dataclass(frozen=True, kw_only=True)
class GetCurrentUserQuery(BaseQuery[CurrentUser]):
    session_token: str | None = field(repr=False)


@dataclass(frozen=True, kw_only=True)
class GetCurrentUserQueryHandler(QueryHandler[GetCurrentUserQuery, CurrentUser]):
    uow: UnitOfWork

    async def handle(self, query: GetCurrentUserQuery) -> CurrentUser:
        async with self.uow as uow:
            session = await require_active_session(
                query.session_token,
                uow.sessions,
            )
            user = await uow.users.get_by_id(session.user_id)
            if user is None:
                raise AuthenticationRequiredError()

            return CurrentUser(id=user.id, email=user.email.to_raw())
