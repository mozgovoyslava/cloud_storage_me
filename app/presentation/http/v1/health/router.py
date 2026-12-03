from fastapi import APIRouter

from presentation.http.responses import SuccessResponse
from presentation.http.v1.health.schemas import HealthResponse


router = APIRouter(
    prefix="/health",
    tags=["health"],
)


@router.get(
    "",
    summary="Проверка работоспособности приложения",
)
async def health() -> SuccessResponse[HealthResponse]:
    return SuccessResponse[HealthResponse](result=HealthResponse())
