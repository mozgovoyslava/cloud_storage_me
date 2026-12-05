from collections.abc import AsyncIterator
from contextlib import AbstractAsyncContextManager
from typing import Annotated
from urllib.parse import quote
from uuid import UUID

from dishka.integrations.fastapi import DishkaRoute, FromDishka, inject
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from fastapi.responses import StreamingResponse

from application.cloud_storage.dto import StorageDownload
from application.cloud_storage.queries.download_resource import DownloadStorageResourceQuery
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
        403: {"model": ErrorResponse},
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


@inject
async def _download_context(
    connection_id: UUID,
    ref: Annotated[str, Query(description="Значение ref из списка файлов")],
    request: Request,
    user: AuthenticatedUser,
    query_bus: FromDishka[QueryBus],
) -> AbstractAsyncContextManager[StorageDownload]:
    if len(request.query_params.getlist("ref")) > 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Укажите один ref на запрос",
        )

    return await query_bus.ask(
        DownloadStorageResourceQuery(
            connection_id=connection_id,
            user_id=user.id,
            ref=FileRef(ref),
        ),
    )


async def _open_download(
    context: Annotated[AbstractAsyncContextManager[StorageDownload], Depends(_download_context)],
) -> AsyncIterator[StorageDownload]:
    async with context as download:
        yield download


@router.get(
    "/{connection_id}/files/download",
    summary="Скачать файл или папку из облачного хранилища",
    response_class=StreamingResponse,
    responses={
        200: {
            "description": "Файл или архив папки",
            "content": {
                "application/octet-stream": {"schema": {"type": "string", "format": "binary"}},
                "application/zip": {"schema": {"type": "string", "format": "binary"}},
            },
        },
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
async def download_storage_file(
    download: Annotated[StorageDownload, Depends(_open_download, scope="request")],
) -> StreamingResponse:
    filename = quote(download.filename, safe="")
    return StreamingResponse(
        download.body,
        media_type=download.media_type,
        headers={
            "Cache-Control": "no-store",
            "Content-Disposition": f"attachment; filename*=UTF-8''{filename}",
        },
    )
