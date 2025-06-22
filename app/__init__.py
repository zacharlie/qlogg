import os

# fix protobuf compatibility issue with ChromaDB before any imports
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.api.auth import router as api_auth_router
from app.api.base import router as base_router
from app.api.docs import router as docs_router
from app.api.harvest import router as harvest_router
from app.api.harvest_web import router as harvest_web_router
from app.api.integrations import router as integrations_router
from app.api.pages import router as pages_router
from app.api.routes import router as api_router
from app.auth.routes import router as auth_router
from app.core.db import DatabaseManager
from app.core.errors import register_exception_handlers
from app.core.middleware import AuthMiddleware, ErrorHandlingMiddleware
from app.core.settings import settings
from app.mcp.qlogg_integration_server import QloggMCPServer
from app.services.integrations import (
    GitHubIntegrationService,
    QGISChangelogService,
    QGISWebsiteService,
)
from app.services.integrations.base import ServiceRegistry
from app.services.users import UserService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    # startup
    app.state.settings = settings
    app.state.logger = settings.logger  # use property for type safety
    app.state.logger.info("Qlogg application starting...")

    # initialize database with app instance for proper logging
    try:
        app.state.db = DatabaseManager(app)
        await app.state.db.initialize()
        app.state.logger.info("Database initialization completed")

        # initialize user service with app
        app.state.user_service = UserService(app)
        await app.state.user_service.initialize()
        app.state.logger.info("User service initialization completed")

        # initialize integration services
        app.state.logger.info("Initializing integration services...")

        # create service registry with app
        app.state.service_registry = ServiceRegistry(app)

        app.state.integration_server = QloggMCPServer(app)

        # create service instances with app
        github_service = GitHubIntegrationService(app, settings.GITHUB_BASE_URL)  # type: ignore
        website_service = QGISWebsiteService(app, settings.QGIS_WEBSITE_URL)  # type: ignore
        changelog_service = QGISChangelogService(app, settings.QGIS_CHANGELOG_URL)  # type: ignore

        # register services
        app.state.service_registry.register(github_service)
        app.state.service_registry.register(website_service)
        app.state.service_registry.register(changelog_service)

        # initialize services
        await github_service.initialize()
        await website_service.initialize()
        await changelog_service.initialize()

        app.state.logger.info("Integration services initialization completed")

    except Exception as e:
        app.state.logger.error(f"Failed to initialize database: {e}")
        raise

    # TODO: initialize ADK and agents

    yield

    # shutdown
    app.state.logger.info("Qlogg application shutting down...")

    # cleanup database
    if hasattr(app.state, "integration_server"):
        try:
            await app.state.integration_server.cleanup()
        except Exception as e:
            app.state.logger.error(f"Error during integration server cleanup: {e}")

    # cleanup integration services
    if hasattr(app.state, "service_registry"):
        app.state.logger.info("Cleaning up integration services...")
        try:
            for (
                service_name,
                service,
            ) in app.state.service_registry.get_all_services().items():
                try:
                    await service.cleanup()
                    app.state.logger.info(f"Cleaned up {service_name}")
                except Exception as e:
                    app.state.logger.error(f"Failed to cleanup {service_name}: {e}")
        except Exception as e:
            app.state.logger.error(f"Error during integration services cleanup: {e}")

    # cleanup database
    if hasattr(app.state, "db"):
        try:
            await app.state.db.close()
        except Exception as e:
            app.state.logger.error(f"Error during database cleanup: {e}")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered multi-agent system for QGIS changelog management",
    docs_url=None,  # disable default docs
    redoc_url=None,  # disable default redoc
    lifespan=lifespan,
)

# register exception handlers
register_exception_handlers(app)

# setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)

# mount static files
app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")

# mount documentation - serve MkDocs build output at /docs
docs_dir = settings.BASE_DIR / "app" / "docs"
if docs_dir.exists():
    app.mount("/docs", StaticFiles(directory=str(docs_dir), html=True), name="docs")

# include routers
app.include_router(base_router)  # base routes at root
app.include_router(docs_router)  # custom API docs
app.include_router(api_router, prefix="/api")
app.include_router(api_auth_router, prefix="/api")
app.include_router(integrations_router, prefix="/api")
app.include_router(harvest_router)
app.include_router(harvest_web_router)
app.include_router(auth_router)
app.include_router(pages_router)

# add middleware (order matters - error handling first, then auth, then session)
app.add_middleware(ErrorHandlingMiddleware)
app.add_middleware(AuthMiddleware)
app.add_middleware(SessionMiddleware, secret_key=settings.JWT_SECRET_KEY)

# configure session middleware for flash message persistence
app.add_middleware(SessionMiddleware, secret_key=settings.JWT_SECRET_KEY)
