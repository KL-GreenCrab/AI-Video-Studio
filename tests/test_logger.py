"""Tests for application logging and exception compatibility."""

import json
import logging
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import yaml

from ai_video_studio.core.config_manager import ConfigError, ConfigManager
from ai_video_studio.core.exceptions import ApplicationError, LoggingSetupError
from ai_video_studio.utils.logger import LOG_FILENAME, LOGGER_NAME, configure_logging


@pytest.fixture(autouse=True)
def restore_logger() -> Iterator[None]:
    logger = logging.getLogger(LOGGER_NAME)
    original_handlers = logger.handlers.copy()
    original_level, original_propagate = logger.level, logger.propagate
    yield
    for handler in logger.handlers.copy():
        if handler not in original_handlers:
            logger.removeHandler(handler)
            handler.close()
    logger.setLevel(original_level)
    logger.propagate = original_propagate


def test_writes_one_utf8_json_record_using_config(tmp_path: Path) -> None:
    log_dir = tmp_path / "nhật-ký"
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        yaml.safe_dump({"log_dir": str(log_dir), "output_dir": "output"}, allow_unicode=True),
        encoding="utf-8",
    )
    config = ConfigManager().load(config_file)
    logger = configure_logging(config.log_dir)
    assert configure_logging(log_dir) is logger
    logger.debug("Filtered message")
    logger.info("Video %s\nĐã xử lý", "mẫu")

    line, = (log_dir / LOG_FILENAME).read_text(encoding="utf-8").splitlines()
    entry = json.loads(line)
    assert entry["logger"] == LOGGER_NAME
    assert entry["level"] == "INFO"
    assert entry["message"] == "Video mẫu\nĐã xử lý"
    assert datetime.fromisoformat(entry["timestamp"]).utcoffset() == timedelta(0)


def test_reconfigure_preserves_previous_logger_after_failed_setup(tmp_path: Path) -> None:
    first_dir = tmp_path / "first"
    logger = configure_logging(first_dir)
    blocked_dir = tmp_path / "blocked"
    blocked_dir.touch()

    with pytest.raises(LoggingSetupError) as error:
        configure_logging(blocked_dir)

    assert isinstance(error.value, ApplicationError)
    assert isinstance(error.value.__cause__, OSError)
    logger.info("Old destination still works")
    second_dir = tmp_path / "second"
    configure_logging(second_dir)
    logger.info("New destination works")
    assert "New destination" not in (first_dir / LOG_FILENAME).read_text(encoding="utf-8")
    assert "Old destination" in (first_dir / LOG_FILENAME).read_text(encoding="utf-8")
    assert "New destination" in (second_dir / LOG_FILENAME).read_text(encoding="utf-8")


def test_config_error_matches_application_and_existing_callers(tmp_path: Path) -> None:
    with pytest.raises(ApplicationError) as error:
        ConfigManager().load(tmp_path / "missing.yaml")

    assert isinstance(error.value, ConfigError)
    assert isinstance(error.value, ValueError)
