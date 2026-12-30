"""Logging scoped to one operation, independent of the host application's loggers."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from logging.handlers import RotatingFileHandler

from .config import Settings


@contextmanager
def application_log(settings: Settings) -> Iterator[logging.Logger]:
    handler = RotatingFileHandler(
        settings.log_dir / "app.log", maxBytes=1_048_576, backupCount=3,
        encoding="utf-8",
    )
    try:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger = logging.Logger("youtube_downloader", level=settings.log_level)
        logger.addHandler(handler)
        yield logger
    finally:
        handler.close()
