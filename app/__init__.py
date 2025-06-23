import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.core.db import DatabaseManager
from app.core.router import register_app_routes
from app.core.settings import settings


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

# add session middleware for OAuth
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

# mount static files (public access)
app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")

# mount static files at /docs
app.mount(
    "/docs",
    StaticFiles(directory=settings.DOCS_DIR, html=True),
    name="docs",
)


register_app_routes(app)
