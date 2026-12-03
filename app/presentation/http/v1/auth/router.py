from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Cookie, Response, status

from application.auth.commands.login import LoginCommand
from application.auth.commands.logout import LogoutCommand
from application.auth.commands.register_user import RegisterUserCommand
from application.common.commands.command_bus import CommandBus
from presentation.config import Config
from presentation.http.responses import ErrorResponse, SuccessResponse
from presentation.http.v1.auth.schemas import (
    LoginRequest,
    RegisterUserRequest,
    RegisterUserResponse,
)


router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    route_class=DishkaRoute,
)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация пользователя",
    responses={
        409: {"model": ErrorResponse, "description": "Пользователь с таким email уже существует"},
        422: {"model": ErrorResponse},
    },
)
async def register_user(
    body: RegisterUserRequest,
    command_bus: FromDishka[CommandBus],
) -> SuccessResponse[RegisterUserResponse]:
    command = RegisterUserCommand(
        email=body.email,
        password=body.password.get_secret_value(),
    )
    user_id = await command_bus.execute(command)
    return SuccessResponse[RegisterUserResponse](result=RegisterUserResponse(user_id=user_id))


@router.post(
    "/login",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Вход по email и паролю",
    responses={
        401: {"model": ErrorResponse, "description": "Неверный email или пароль"},
        422: {"model": ErrorResponse},
    },
)
async def login(
    body: LoginRequest,
    command_bus: FromDishka[CommandBus],
    config: FromDishka[Config],
) -> Response:
    result = await command_bus.execute(
        LoginCommand(
            email=body.email,
            password=body.password.get_secret_value(),
        )
    )

    response = Response(
        status_code=status.HTTP_204_NO_CONTENT,
        headers={"Cache-Control": "no-store"},
    )
    response.set_cookie(
        key="session",
        value=result.session_token,
        expires=result.expires_at,
        path="/api",
        secure=config.session_cookie_secure,
        httponly=True,
        samesite="lax",
    )
    return response


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Завершить текущую сессию",
    responses={422: {"model": ErrorResponse}},
)
async def logout(
    command_bus: FromDishka[CommandBus],
    config: FromDishka[Config],
    session_token: Annotated[str | None, Cookie(alias="session")] = None,
) -> Response:
    await command_bus.execute(LogoutCommand(session_token=session_token))

    response = Response(
        status_code=status.HTTP_204_NO_CONTENT,
        headers={"Cache-Control": "no-store"},
    )
    response.delete_cookie(
        key="session",
        path="/api",
        secure=config.session_cookie_secure,
        httponly=True,
        samesite="lax",
    )
    return response
