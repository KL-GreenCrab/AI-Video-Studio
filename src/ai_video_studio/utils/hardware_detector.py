"""Collect RAM and NVIDIA GPU information for the environment report."""

import csv
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class GpuInfo:
    name: str
    vram_mib: int | None
    driver_version: str


@dataclass(frozen=True)
class HardwareInfo:
    ram_bytes: int | None
    ram_error: str | None
    gpus: tuple[GpuInfo, ...]
    gpu_error: str | None


class HardwareDetector:
    def detect(self) -> HardwareInfo:
        try:
            import psutil

            ram_bytes = psutil.virtual_memory().total
            ram_error = None
        except (ImportError, OSError):
            ram_bytes = None
            ram_error = "Unable to query RAM with psutil"

        gpus, gpu_error = self._detect_gpus()
        return HardwareInfo(ram_bytes, ram_error, gpus, gpu_error)

    def _detect_gpus(self) -> tuple[tuple[GpuInfo, ...], str | None]:
        try:
            result = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=name,memory.total,driver_version",
                    "--format=csv,noheader,nounits",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
                check=True,
            )
            gpus = []
            for name, memory, driver in csv.reader(
                result.stdout.splitlines(), skipinitialspace=True
            ):
                memory = memory.strip()
                vram_mib = None if memory in {"N/A", "[N/A]"} else int(memory)
                gpus.append(GpuInfo(name.strip(), vram_mib, driver.strip()))
        except FileNotFoundError:
            return (), "nvidia-smi was not found on PATH"
        except subprocess.TimeoutExpired:
            return (), "nvidia-smi timed out"
        except subprocess.CalledProcessError as exc:
            return (), f"nvidia-smi returned exit code {exc.returncode}"
        except OSError:
            return (), "Unable to launch nvidia-smi"
        except (ValueError, csv.Error):
            return (), "Unrecognized nvidia-smi output"

        return tuple(gpus), None if gpus else "No NVIDIA GPU reported"
