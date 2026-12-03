from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from pydantic import BeforeValidator

from application.auth.exceptions.session import AuthenticationRequiredError
from application.auth.session import hash_session_token
from application.common.commands.command_bus import CommandBus
from application.common.pagination import DEFAULT_PAGE_LIMIT, MAX_PAGE_LIMIT, PaginationParams
from application.common.queries.query_bus import QueryBus
from application.storage_connection.commands.complete_authorization import (
    CompleteStorageAuthorizationCommand,
)
from application.storage_connection.commands.disconnect import DisconnectStorageConnectionCommand
from application.storage_connection.commands.start_connection import StartStorageConnectionCommand
from application.storage_connection.dto import StorageConnectionSummary
from application.storage_connection.exceptions import InvalidStorageAuthorizationAttemptError
from application.storage_connection.filters import StorageConnectionFilters
from application.storage_connection.quries.list_connections import ListStorageConnectionsQuery
from domain.storage_connection.enums import ConnectionStatus, ProviderType
from presentation.config import Config
from presentation.http.auth import AuthenticatedUser, session_cookie
from presentation.http.responses import ErrorResponse, PaginatedResponse, Pagination, SuccessResponse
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
    responses={
        401: {"model": ErrorResponse, "description": "Необходимо войти в аккаунт"},
        422: {"model": ErrorResponse},
    },
)
async def list_storage_connections(
    response: Response,
    user: AuthenticatedUser,
    query_bus: FromDishka[QueryBus],
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=MAX_PAGE_LIMIT)] = DEFAULT_PAGE_LIMIT,
    provider: ProviderType | None = None,
    connection_status: Annotated[ConnectionStatus | None, Query(alias="status")] = None,
) -> PaginatedResponse[StorageConnectionSummary]:
    page = await query_bus.ask(
        ListStorageConnectionsQuery(
            user_id=user.id,
            filters=StorageConnectionFilters(provider=provider, status=connection_status),
            pagination=PaginationParams(offset=offset, limit=limit),
        ),
    )
    response.headers["Cache-Control"] = "no-store"
    return PaginatedResponse[StorageConnectionSummary](
        result=page.items,
        pagination=Pagination(
            offset=page.pagination.offset,
            limit=page.pagination.limit,
            total=page.total,
        ),
    )


@router.delete(
    "/storage-connections/{connection_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить подключение облачного хранилища",
    responses={
        401: {"model": ErrorResponse, "description": "Необходимо войти в аккаунт"},
        422: {"model": ErrorResponse},
    },
)
async def disconnect_storage_connection(
    connection_id: UUID,
    user: AuthenticatedUser,
    command_bus: FromDishka[CommandBus],
) -> Response:
    await command_bus.execute(
        DisconnectStorageConnectionCommand(
            connection_id=connection_id,
            user_id=user.id,
        ),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/storage-connections/{provider}/authorize",
    summary="Начать подключение облачного хранилища",
    responses={
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
async def start_storage_connection(
    provider: ProviderType,
    response: Response,
    user: AuthenticatedUser,
    session_token_hash: SessionTokenHash,
    command_bus: FromDishka[CommandBus],
    config: FromDishka[Config],
) -> SuccessResponse[StorageAuthorizationUrlResponse]:
    result = await command_bus.execute(
        StartStorageConnectionCommand(
            user_id=user.id,
            provider=provider,
            session_token_hash=session_token_hash,
        ),
    )
    set_oauth_attempt_cookie(response, result.attempt, config)
    response.headers["Cache-Control"] = "no-store"
    return SuccessResponse[StorageAuthorizationUrlResponse](
        result=StorageAuthorizationUrlResponse(authorization_url=result.authorization_url),
    )


@router.get("/cloud-connections/{provider}/callback", include_in_schema=False)
@router.get(
    "/storage-connections/{provider}/callback",
    summary="Завершить подключение облачного хранилища",
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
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
) -> SuccessResponse[StorageConnectionCreatedResponse]:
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
    return SuccessResponse[StorageConnectionCreatedResponse](
        result=StorageConnectionCreatedResponse(connection_id=connection_id),
    )
