from fastapi import APIRouter

from presentation.http.v1.health.schemas import HealthResponse


router = APIRouter(
    prefix="/health",
    tags=["health"],
)


@router.get(
    "",
    response_model=HealthResponse,
    summary="Проверка работоспособности приложения",
)
async def health() -> HealthResponse:
    return HealthResponse()