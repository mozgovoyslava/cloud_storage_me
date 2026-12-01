from fastapi import APIRouter, Response

from application.user.queries.get_current_user import CurrentUser
from presentation.http.auth import AuthenticatedUser


router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.get(
    "/me",
    summary="Получить текущего пользователя",
    responses={401: {"description": "Необходимо войти в аккаунт"}},
)
async def get_current_user(
    response: Response,
    user: AuthenticatedUser,
) -> CurrentUser:
    response.headers["Cache-Control"] = "no-store"
    return user
