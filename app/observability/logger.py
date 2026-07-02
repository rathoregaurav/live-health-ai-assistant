"""Structured logging with Loguru (M1, M12)."""

import sys
from loguru import logger as _logger
from app.config import settings

# Remove default handler
_logger.remove()

# Add console handler with structured format
_logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
    level=settings.log_level,
    colorize=True,
)

# Add file handler for persistent logs
_logger.add(
    "data/logs/healthai_{time:YYYY-MM-DD}.log",
    format="{time} | {level} | {name}:{function}:{line} | {message}",
    level="DEBUG",
    rotation="1 day",
    retention="7 days",
    compression="gz",
)

logger = _logger