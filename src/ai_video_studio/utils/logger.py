"""Configure the AI Video Studio JSON Lines log."""

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock

from ai_video_studio.core.exceptions import LoggingSetupError

LOGGER_NAME = "ai_video_studio"
LOG_FILENAME = "ai_video_studio.log"
_setup_lock = Lock()


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info and record.exc_info[0] is not None:
            entry["exception_type"] = record.exc_info[0].__name__
        return json.dumps(entry, ensure_ascii=False)


class _ApplicationFileHandler(logging.FileHandler):
    """Identify the handler owned by this module."""


def configure_logging(log_dir: Path) -> logging.Logger:
    """Configure INFO-level file logging before starting background workers."""
    logger = logging.getLogger(LOGGER_NAME)
    with _setup_lock:
        try:
            log_path = (log_dir / LOG_FILENAME).resolve()
            previous = next(
                (handler for handler in logger.handlers if isinstance(handler, _ApplicationFileHandler)),
                None,
            )
            if previous is not None and Path(previous.baseFilename) == log_path:
                return logger
            log_path.parent.mkdir(parents=True, exist_ok=True)
            handler = _ApplicationFileHandler(log_path, encoding="utf-8", errors="backslashreplace")
        except OSError as exc:
            raise LoggingSetupError(f"Cannot initialize logging in '{log_dir}'") from exc

        handler.setFormatter(_JsonFormatter())
        logger.setLevel(logging.INFO)
        logger.propagate = False
        if previous is not None:
            logger.removeHandler(previous)
        logger.addHandler(handler)
        if previous is not None:
            previous.close()
    return logger
