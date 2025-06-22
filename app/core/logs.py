import logging
import sys
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from app.utils.time import now


def get_local_logger(
    name: str = __name__,
    log_level: int = logging.DEBUG,
    log_dir: str | Path | None = None,
    rotation_interval: str = "H",
) -> logging.Logger:
    """
    Configure a local logger with time-based rotation and console output.

    Args:
        name: Logger name (defaults to module name)
        log_level: Logging level (defaults to DEBUG)
        log_dir: Directory for log files (defaults to app/logs)
        rotation_interval: Log rotation interval (default hourly)

    Returns:
        logging.Logger: Configured logger instance with time-based rotation
    """
    if log_dir is None:
        log_dir = Path("app/logs")

    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    # create .gitkeep file
    gitkeep_path = log_dir / ".gitkeep"
    if not gitkeep_path.exists():
        gitkeep_path.touch()

    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    # clear existing handlers
    logger.handlers.clear()

    # create formatters
    if log_level == logging.DEBUG:
        console_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    else:
        console_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    # file formatter - structured for parsing
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(log_level)

    # file handler with time-based rotation
    log_filename = log_dir / f"qlogg_{now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = TimedRotatingFileHandler(
        filename=str(log_filename),
        when=rotation_interval,
        interval=1,
        backupCount=24,  # keep 24 hours of logs
        encoding="utf-8",
    )
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(log_level)

    # add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
