"""Check environment reporting without requiring the tools on the test machine."""

import subprocess
from importlib.metadata import PackageNotFoundError

import pytest

from ai_video_studio.utils import environment_checker
from ai_video_studio.utils.environment_checker import EnvironmentChecker
from ai_video_studio.utils.hardware_detector import HardwareDetector


@pytest.fixture(autouse=True)
def isolated_platform_query(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        environment_checker.platform, "platform", lambda: "Test Windows"
    )


def test_report_with_tools_and_gpu(monkeypatch: pytest.MonkeyPatch) -> None:
    def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        assert kwargs["timeout"] == 5
        output = (
            '"NVIDIA, Sample", 4096, 592.00\nSecond GPU, [N/A], 592.00\n'
            if args[0] == "nvidia-smi"
            else f"{args[0]} version 9.1\nbuild details"
        )
        return subprocess.CompletedProcess(args, 0, stdout=output)

    monkeypatch.setattr(subprocess, "run", run)
    report = EnvironmentChecker().collect()

    assert report.ready
    assert report.hardware.ram_bytes > 0
    assert report.hardware.gpus[0].name == "NVIDIA, Sample"
    assert report.hardware.gpus[0].vram_mib == 4096
    assert report.hardware.gpus[1].vram_mib is None
    assert report.tools["ffprobe"].version_line == "ffprobe version 9.1"
    assert report.packages["PySide6"]


def test_report_retains_results_when_checks_fail(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if args[0] == "ffmpeg":
            raise subprocess.TimeoutExpired(args, 5)
        raise FileNotFoundError(args[0])

    def version(name: str) -> str:
        if name == "PySide6":
            raise PackageNotFoundError(name)
        return "1.0"

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(environment_checker, "version", version)
    report = EnvironmentChecker().collect()

    assert not report.ready
    assert report.hardware.ram_bytes > 0
    assert report.hardware.gpus == ()
    assert "not found" in report.hardware.gpu_error
    assert "timed out" in report.tools["ffmpeg"].error
    assert "not found" in report.tools["ffprobe"].error
    assert report.packages["PySide6"] is None
    assert report.packages["psutil"] == "1.0"


def test_invalid_gpu_output_is_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(args, 0, stdout="unexpected output")

    monkeypatch.setattr(subprocess, "run", run)
    hardware = HardwareDetector().detect()

    assert hardware.gpus == ()
    assert hardware.gpu_error == "Unrecognized nvidia-smi output"
