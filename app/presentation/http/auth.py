from typing import Annotated

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import Depends
from fastapi.security import APIKeyCookie

from application.common.queries.query_bus import QueryBus
from application.user.dto import CurrentUser
from application.user.queries.get_current_user import GetCurrentUserQuery


session_cookie = APIKeyCookie(name="session", scheme_name="SessionCookie", auto_error=False)


@inject
async def require_current_user(
    session_token: Annotated[str | None, Depends(session_cookie)],
    query_bus: FromDishka[QueryBus],
) -> CurrentUser:
    return await query_bus.ask(GetCurrentUserQuery(session_token=session_token))


AuthenticatedUser = Annotated[CurrentUser, Depends(require_current_user)]
