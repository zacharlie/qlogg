"""
centralized settings management for the application
"""

from logging import Logger

from pydantic import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with dynamic environment file loading and validation"""

    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file_encoding="utf-8",
        validate_default=True,
        extra="ignore",
    )

    VERBOSE_MODE: bool = False  # extra conditional for manual deep debug/testing
    LOG_REQUESTS: bool = False  # Log all requests and responses to local files
    LOGGER: Logger | None = None  # set after env loading


settings = Settings()
