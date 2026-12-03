from datetime import UTC, datetime
from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BeforeValidator

from application.auth.exceptions.session import AuthenticationRequiredError
from application.auth.session import hash_session_token
from application.common.commands.command_bus import CommandBus
from application.common.queries.query_bus import QueryBus
from application.storage_connection.commands.complete_authorization import (
    CompleteStorageAuthorizationCommand,
)
from application.storage_connection.commands.start_connection import StartStorageConnectionCommand
from application.storage_connection.dto import StorageConnectionSummary
from application.storage_connection.exceptions import InvalidStorageAuthorizationAttemptError
from application.storage_connection.quries.list_connections import ListStorageConnectionsQuery
from domain.storage_connection.enums import ProviderType
from presentation.config import Config
from presentation.http.auth import AuthenticatedUser, session_cookie
from presentation.http.v1.storage_connections.oauth_attempt_cookie import (
    delete_oauth_attempt_cookie,
    read_oauth_attempt_cookie,
    set_oauth_attempt_cookie,
)
from presentation.http.v1.storage_connections.schemas import (
    StorageAuthorizationUrlResponse,
    StorageConnectionCreatedResponse,
)


router = APIRouter(
    tags=["storage-connections"],
    route_class=DishkaRoute,
)


async def _session_token_hash(
    token: Annotated[str | None, Depends(session_cookie)],
) -> str:
    if not token:
        raise AuthenticationRequiredError()

    return hash_session_token(token)


def _callback_provider(value: str) -> str | ProviderType:
    return {
        "google-drive": ProviderType.GOOGLE,
        "yandex-disk": ProviderType.YANDEX,
    }.get(value, value)


SessionTokenHash = Annotated[str, Depends(_session_token_hash)]
CallbackProvider = Annotated[ProviderType, BeforeValidator(_callback_provider)]


@router.get(
    "/storage-connections",
    summary="Получить список подключений",
    responses={401: {"description": "Необходимо войти в аккаунт"}},
)
async def list_storage_connections(
    response: Response,
    user: AuthenticatedUser,
    query_bus: FromDishka[QueryBus],
) -> list[StorageConnectionSummary]:
    connections = await query_bus.ask(ListStorageConnectionsQuery(user_id=user.id))
    response.headers["Cache-Control"] = "no-store"
    return connections


@router.post(
    "/storage-connections/{provider}/authorize",
    summary="Начать подключение облачного хранилища",
)
async def start_storage_connection(
    provider: ProviderType,
    response: Response,
    user: AuthenticatedUser,
    session_token_hash: SessionTokenHash,
    command_bus: FromDishka[CommandBus],
    config: FromDishka[Config],
) -> StorageAuthorizationUrlResponse:
    result = await command_bus.execute(
        StartStorageConnectionCommand(
            user_id=user.id,
            provider=provider,
            session_token_hash=session_token_hash,
        ),
    )
    set_oauth_attempt_cookie(response, result.attempt, config)
    response.headers["Cache-Control"] = "no-store"
    return StorageAuthorizationUrlResponse(authorization_url=result.authorization_url)


@router.get("/cloud-connections/{provider}/callback", include_in_schema=False)
@router.get(
    "/storage-connections/{provider}/callback",
    summary="Завершить подключение облачного хранилища",
)
async def complete_storage_connection(
    provider: CallbackProvider,
    request: Request,
    response: Response,
    user: AuthenticatedUser,
    session_token_hash: SessionTokenHash,
    command_bus: FromDishka[CommandBus],
    config: FromDishka[Config],
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> StorageConnectionCreatedResponse:
    if not state:
        raise InvalidStorageAuthorizationAttemptError()

    attempt = read_oauth_attempt_cookie(request, provider, config)
    if error is not None:
        attempt.validate_callback(
            user_id=user.id,
            provider=provider,
            session_token_hash=session_token_hash,
            state=state,
            now=datetime.now(UTC),
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Провайдер не завершил авторизацию",
        )

    if not code:
        raise InvalidStorageAuthorizationAttemptError()

    connection_id = await command_bus.execute(
        CompleteStorageAuthorizationCommand(
            user_id=user.id,
            provider=provider,
            session_token_hash=session_token_hash,
            state=state,
            code=code,
            attempt=attempt,
        ),
    )
    delete_oauth_attempt_cookie(response, provider, config)
    response.headers["Cache-Control"] = "no-store"
    return StorageConnectionCreatedResponse(connection_id=connection_id)
