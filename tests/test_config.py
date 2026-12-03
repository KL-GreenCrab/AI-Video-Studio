"""Tests for YAML configuration loading and validation."""

from pathlib import Path

import pytest
import yaml

from ai_video_studio.core.config_manager import AppConfig, ConfigError, ConfigManager

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_load_default_from_another_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    config = ConfigManager().load()

    assert isinstance(config, AppConfig)
    assert config.log_dir == PROJECT_ROOT / "workspace" / "logs"
    assert config.output_dir == PROJECT_ROOT / "workspace" / "output"


def test_load_custom_absolute_and_relative_directories(tmp_path: Path) -> None:
    log_dir = tmp_path / "nhật ký"
    config_file = tmp_path / "custom.yaml"
    config_file.write_text(
        yaml.safe_dump(
            {"log_dir": str(log_dir), "output_dir": "workspace/custom-output"},
            allow_unicode=True,
        ),
        encoding="utf-8-sig",
    )

    config = ConfigManager().load(config_file)

    assert config.log_dir == log_dir
    assert config.output_dir == PROJECT_ROOT / "workspace" / "custom-output"
    assert not log_dir.exists()


def test_missing_file_reports_path(tmp_path: Path) -> None:
    config_file = tmp_path / "missing.yaml"

    with pytest.raises(ConfigError, match="Cannot read configuration") as error:
        ConfigManager().load(config_file)

    assert str(config_file) in str(error.value)


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("log_dir: [", "Invalid YAML.*line"),
        ("", "YAML mapping"),
        ("- workspace/logs", "YAML mapping"),
        ("log_dir: workspace/logs", "output_dir: Field required"),
        ("log_dir: 42\noutput_dir: output", "log_dir: .*non-empty path"),
        ("log_dir: '  '\noutput_dir: output", "log_dir: .*non-empty path"),
        ("log_dir: logs\noutput_dir: output\nextra: true", "extra: Extra inputs"),
    ],
)
def test_invalid_config_reports_file_and_problem(
    tmp_path: Path, content: str, message: str
) -> None:
    config_file = tmp_path / "invalid.yaml"
    config_file.write_text(content, encoding="utf-8")

    with pytest.raises(ConfigError, match=message) as error:
        ConfigManager().load(config_file)

    assert str(config_file) in str(error.value)
