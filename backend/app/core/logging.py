import logging
import sys
from typing import Any, Dict

from loguru import logger

from .config import get_settings


class InterceptHandler(logging.Handler):
    """Redirect standard logging to Loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1
        logger.bind(module=record.module).opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def configure_logging(extra: Dict[str, Any] | None = None) -> None:
    """Configure global logging."""
    settings = get_settings()
    logger.remove()
    logger.add(
        sys.stderr,
        colorize=True,
        enqueue=True,
        backtrace=True,
        diagnose=False,
        level=settings.log_level.upper(),
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    )
    logging.basicConfig(handlers=[InterceptHandler()], level=settings.log_level.upper())
    if extra:
        logger.bind(**extra)
