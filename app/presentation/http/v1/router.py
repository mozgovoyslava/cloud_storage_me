from fastapi import APIRouter

from presentation.http.v1.auth.router import router as auth_router
from presentation.http.v1.health.router import router as health_router
from presentation.http.v1.storage_connections.router import router as storage_connections_router
from presentation.http.v1.users.router import router as users_router


router = APIRouter(prefix="/v1")

router.include_router(health_router)
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(storage_connections_router)