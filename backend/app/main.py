from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import init_db
from app.core.logging import logger
from app.services.decoys.manager import decoy_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager for startup and shutdown hooks."""
    logger.info("Initializing TRAPSENSE backend services [environment: %s]", settings.ENVIRONMENT)

    # Initialize database tables
    try:
        await init_db()
    except Exception as exc:
        logger.warning("Database schema initialization deferred or failed: %s", exc)

    logger.info("Deception subsystems registered: decoys, logging, analysis, scoring, adaptive")

    if settings.DECOY_AUTO_START:
        try:
            await decoy_manager.start_decoy()
        except Exception as exc:
            logger.error("Failed to auto-start default decoy: %s", exc)

    yield

    logger.info("Shutting down TRAPSENSE backend services")
    await decoy_manager.stop_all()


def create_application() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.DESCRIPTION,
        version=settings.VERSION,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS Middleware configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include root health check and versioned API router
    app.include_router(health_router, prefix="", tags=["Root Health"])
    app.include_router(api_router, prefix=settings.API_V1_STR)

    @app.get("/", tags=["Root"])
    async def root():
        """Root endpoint describing project and API documentation links."""
        return {
            "project": settings.PROJECT_NAME,
            "title": settings.DESCRIPTION,
            "version": settings.VERSION,
            "status": "operational",
            "docs_url": "/docs",
            "health_url": f"{settings.API_V1_STR}/health",
        }

    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG,
    )
