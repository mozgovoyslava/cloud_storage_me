from contextlib import asynccontextmanager

import uvicorn
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from presentation.config import load_config
from presentation.di.container import build_container
from presentation.http.exception_handlers import setup_exception_handlers
from presentation.http.v1.router import router as v1_router


def create_app() -> FastAPI:
    container = build_container()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        try:
            yield
        finally:
            await container.close()

    app = FastAPI(
        title="Cloud Storage",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
        swagger_ui_oauth2_redirect_url=None,
        lifespan=lifespan,
    )
    setup_dishka(container=container, app=app)
    setup_exception_handlers(app)
    app.include_router(v1_router, prefix="/api")
    return app


def main() -> None:
    config = load_config()

    uvicorn.run(
        "presentation.main:create_app",
        factory=True,
        host=config.host,
        port=config.port,
        reload=config.reload,
    )


if __name__ == "__main__":
    main()
