"""
centralized settings management for the application
"""

from logging import Logger
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with dynamic environment file loading and validation"""

    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file_encoding="utf-8",
        validate_default=True,
        extra="ignore",
        env_file=[".env", ".env.local", ".env.production"],
    )

    # Application
    APP_NAME: str = Field(default="Qlogg", description="Application name")
    APP_VERSION: str = Field(default="1.0.0", description="Application version")
    DEBUG: bool = Field(default=True, description="Debug mode")
    VERBOSE_MODE: bool = Field(default=False, description="Verbose logging mode")
    LOG_REQUESTS: bool = Field(
        default=False, description="Log all requests and responses"
    )

    # Paths
    BASE_DIR: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent)
    DATA_DIR: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "data"
    )
    DOCS_DIR: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "docs"
    )
    STATIC_DIR: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "static"
    )
    TEMPLATES_DIR: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "templates"
    )
    LOGS_DIR: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "logs"
    )

    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./app/data/db/qlogg.db",
        description="Database connection URL",
    )

    # Security
    SECRET_KEY: str = Field(
        default="change-me-in-production", description="Secret key for JWT signing"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30, description="Access token expiration in minutes"
    )

    # OAuth - GitHub
    GITHUB_CLIENT_ID: str = Field(default="", description="GitHub OAuth client ID")
    GITHUB_CLIENT_SECRET: str = Field(
        default="", description="GitHub OAuth client secret"
    )
    GITHUB_REDIRECT_URI: str = Field(
        default="http://127.0.0.1:8080/auth/github/callback",
        description="GitHub OAuth redirect URI",
    )
    # CORS
    CORS_ORIGINS: list[str] = Field(
        default=["*"],
        description="CORS allowed origins",
    )
    CORS_METHODS: list[str] = Field(
        default=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        description="CORS allowed methods",
    )
    CORS_HEADERS: list[str] = Field(default=["*"], description="CORS allowed headers")

    # External APIs
    GITHUB_REPO_OWNER: str = Field(
        default="qgis", description="GitHub repository owner"
    )
    GITHUB_REPO_NAME: str = Field(default="QGIS", description="GitHub repository name")

    # Logging setup
    _logger: Logger | None = None

    @property
    def logger(self) -> Logger:
        """Get or create the application logger"""
        if self._logger is None:
            from app.core.logs import get_logger

            self._logger = get_logger(self.APP_NAME, self.DEBUG, self.LOGS_DIR)
        return self._logger

    def model_post_init(self, __context) -> None:
        """Post-init hook to ensure directories exist"""
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        (self.DATA_DIR / "db").mkdir(parents=True, exist_ok=True)
        (self.DATA_DIR / "media").mkdir(parents=True, exist_ok=True)
        (self.DATA_DIR / "vector_store").mkdir(parents=True, exist_ok=True)


settings = Settings()
