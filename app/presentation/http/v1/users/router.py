from fastapi import APIRouter, Response

from application.user.dto import CurrentUser
from presentation.http.auth import AuthenticatedUser
from presentation.http.responses import ErrorResponse, SuccessResponse


router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.get(
    "/me",
    summary="Получить текущего пользователя",
    responses={401: {"model": ErrorResponse, "description": "Необходимо войти в аккаунт"}},
)
async def get_current_user(
    response: Response,
    user: AuthenticatedUser,
) -> SuccessResponse[CurrentUser]:
    response.headers["Cache-Control"] = "no-store"
    return SuccessResponse[CurrentUser](result=user)
