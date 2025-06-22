import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.router import register_app_routes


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

    except Exception as e:
        app.state.logger.error(f"Failed to initialize application: {e}")
        raise

    yield

    app.state.logger.info("Qlogg application shutting down...")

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

register_app_routes(app)
