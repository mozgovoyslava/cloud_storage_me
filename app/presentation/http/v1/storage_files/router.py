from typing import Annotated
from uuid import UUID

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Query, Response

from application.cloud_storage.queries.list_files import ListStorageFilesQuery
from application.common.pagination import DEFAULT_PAGE_LIMIT, MAX_PAGE_LIMIT
from application.common.queries.query_bus import QueryBus
from domain.cloud_storage.value_objects import FileRef
from presentation.http.auth import AuthenticatedUser
from presentation.http.responses import CursorPaginatedResponse, CursorPagination, ErrorResponse
from presentation.http.v1.storage_files.schemas import CloudFileResponse


router = APIRouter(
    prefix="/storage-connections",
    tags=["storage-files"],
    route_class=DishkaRoute,
)


@router.get(
    "/{connection_id}/files",
    summary="Получить содержимое папки облачного хранилища",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
async def list_storage_files(
    connection_id: UUID,
    response: Response,
    user: AuthenticatedUser,
    query_bus: FromDishka[QueryBus],
    folder_ref: Annotated[str | None, Query(description="По умолчанию корневая папка")] = None,
    cursor: Annotated[
        str | None,
        Query(min_length=1, description="next_cursor из предыдущей страницы"),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=MAX_PAGE_LIMIT)] = DEFAULT_PAGE_LIMIT,
) -> CursorPaginatedResponse[CloudFileResponse]:
    page = await query_bus.ask(
        ListStorageFilesQuery(
            user_id=user.id,
            connection_id=connection_id,
            folder_ref=FileRef(folder_ref) if folder_ref is not None else None,
            cursor=cursor,
            limit=limit,
        ),
    )
    response.headers["Cache-Control"] = "no-store"
    return CursorPaginatedResponse[CloudFileResponse](
        result=[CloudFileResponse.from_entity(file) for file in page.items],
        pagination=CursorPagination(limit=limit, next_cursor=page.next_cursor),
    )
