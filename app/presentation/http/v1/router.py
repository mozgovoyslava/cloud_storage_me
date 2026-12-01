from fastapi import APIRouter

from presentation.http.v1.health.router import router as health_router


router = APIRouter(prefix="/v1")

router.include_router(health_router)