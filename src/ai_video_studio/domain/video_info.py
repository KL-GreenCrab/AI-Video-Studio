"""Metadata for a local video and its first audio stream, if present."""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


@dataclass(frozen=True, slots=True)
class AudioInfo:
    codec: str | None
    sample_rate_hz: int | None
    channels: int | None


@dataclass(frozen=True, slots=True)
class VideoInfo:
    path: Path
    duration_seconds: float | None
    width: int
    height: int
    fps: Fraction | None
    video_codec: str | None
    audio: AudioInfo | None
