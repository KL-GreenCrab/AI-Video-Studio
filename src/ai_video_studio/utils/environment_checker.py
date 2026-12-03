"""Report the foundation environment using the active Python interpreter."""

import platform
import subprocess
import sys
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version

from ai_video_studio.utils.hardware_detector import HardwareDetector, HardwareInfo

BASELINE_PACKAGES = (
    "PySide6",
    "pydantic",
    "PyYAML",
    "platformdirs",
    "psutil",
    "pytest",
    "ruff",
)


@dataclass(frozen=True)
class ToolCheck:
    version_line: str | None
    error: str | None = None


@dataclass(frozen=True)
class EnvironmentReport:
    operating_system: str
    python_version: str
    python_supported: bool
    virtual_environment: bool
    hardware: HardwareInfo
    tools: dict[str, ToolCheck]
    packages: dict[str, str | None]

    @property
    def ready(self) -> bool:
        return (
            self.python_supported
            and self.virtual_environment
            and self.hardware.ram_bytes is not None
            and all(tool.error is None for tool in self.tools.values())
            and all(installed is not None for installed in self.packages.values())
        )


class EnvironmentChecker:
    def collect(self) -> EnvironmentReport:
        return EnvironmentReport(
            operating_system=platform.platform(),
            python_version=platform.python_version(),
            python_supported=sys.version_info[:2] == (3, 12),
            virtual_environment=sys.prefix != sys.base_prefix,
            hardware=HardwareDetector().detect(),
            tools={name: self._check_tool(name) for name in ("ffmpeg", "ffprobe")},
            packages={name: self._package_version(name) for name in BASELINE_PACKAGES},
        )

    @staticmethod
    def _package_version(name: str) -> str | None:
        try:
            return version(name)
        except PackageNotFoundError:
            return None

    @staticmethod
    def _check_tool(name: str) -> ToolCheck:
        try:
            result = subprocess.run(
                [name, "-version"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
                check=True,
            )
        except FileNotFoundError:
            return ToolCheck(None, f"{name} was not found on PATH")
        except subprocess.TimeoutExpired:
            return ToolCheck(None, f"{name} timed out")
        except subprocess.CalledProcessError as exc:
            return ToolCheck(None, f"{name} returned exit code {exc.returncode}")
        except OSError:
            return ToolCheck(None, f"Unable to launch {name}")

        first_line, _, _ = result.stdout.strip().partition("\n")
        if not first_line.startswith(f"{name} version "):
            return ToolCheck(None, f"Unrecognized {name} version output")
        return ToolCheck(first_line)
