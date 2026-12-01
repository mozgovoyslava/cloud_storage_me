from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from application.commands.auth.register_user import RegisterUserCommand
from application.commands.command_bus import CommandBus
from presentation.http.v1.auth.schemas import (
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
