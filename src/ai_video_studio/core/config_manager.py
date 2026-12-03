"""Load and validate workspace paths from a YAML configuration file."""

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError, field_validator

from ai_video_studio.core.exceptions import ConfigError

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "default.yaml"


class AppConfig(BaseModel):
    """Validated directories used by the application."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    log_dir: Path
    output_dir: Path

    @field_validator("log_dir", "output_dir", mode="before")
    @classmethod
    def resolve_directory(cls, value: object) -> Path:
        if not isinstance(value, (str, Path)) or not str(value).strip():
            raise ValueError("expected a non-empty path")
        if "\x00" in str(value):
            raise ValueError("path contains a null character")

        directory = Path(value)
        if directory.is_absolute():
            return directory
        if directory.anchor:
            raise ValueError("expected a fully absolute or project-relative path")
        return PROJECT_ROOT / directory


class ConfigManager:
    """Read a configuration without creating or modifying directories."""

    def load(self, path: Path = DEFAULT_CONFIG_PATH) -> AppConfig:
        try:
            content = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            raise ConfigError(f"Cannot read configuration '{path}': {exc}") from exc

        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as exc:
            mark = getattr(exc, "problem_mark", None)
            location = f" (line {mark.line + 1}, column {mark.column + 1})" if mark else ""
            raise ConfigError(f"Invalid YAML in '{path}'{location}") from None

        if not isinstance(data, dict):
            raise ConfigError(f"Configuration '{path}' must contain a YAML mapping")

        try:
            return AppConfig.model_validate(data)
        except ValidationError as exc:
            details = "\n".join(
                f"{'.'.join(map(str, issue['loc']))}: {issue['msg']}"
                for issue in exc.errors(include_input=False, include_url=False)
            )
            raise ConfigError(f"Invalid configuration '{path}':\n{details}") from None
