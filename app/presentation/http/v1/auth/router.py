from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status, Response

from application.commands.auth.login import LoginCommand
from application.commands.auth.register_user import RegisterUserCommand
from application.commands.command_bus import CommandBus
from presentation.config import Config
from presentation.http.v1.auth.schemas import (
    RegisterUserRequest,
    RegisterUserResponse, LoginRequest,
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
        409: {"description": "Пользователь с таким email уже существует"},
    },
)
async def register_user(
    body: RegisterUserRequest,
    command_bus: FromDishka[CommandBus],
) -> RegisterUserResponse:
    command = RegisterUserCommand(
        email=body.email,
        password=body.password.get_secret_value(),
    )

    user_id = await command_bus.execute(command)
    return RegisterUserResponse(user_id=user_id)


@router.post(
    "/login",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Вход по email и паролю",
    responses={
        401: {"description": "Неверный email или пароль"},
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