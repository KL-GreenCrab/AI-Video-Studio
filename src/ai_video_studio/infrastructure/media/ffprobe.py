"""Read local video metadata using ffprobe."""

import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any

from ai_video_studio.core.exceptions import VideoProbeError
from ai_video_studio.domain.video_info import AudioInfo, VideoInfo


def _positive_int(value: Any) -> int | None:
    if value in (None, "", "N/A"):
        return None
    number = int(value)
    return number if number > 0 else None


def _frame_rate(value: Any) -> Fraction | None:
    if value in (None, "", "N/A", "0/0"):
        return None
    rate = Fraction(value)
    return rate if rate > 0 else None


def _duration(value: Any) -> float | None:
    if value in (None, "", "N/A"):
        return None
    seconds = float(value)
    return seconds if math.isfinite(seconds) and seconds >= 0 else None


class FFprobeReader:
    """Read metadata synchronously with a bounded subprocess timeout."""

    def __init__(self, executable: str | Path = "ffprobe", timeout_seconds: float = 15):
        self.executable = str(executable)
        self.timeout_seconds = timeout_seconds

    def read(self, path: Path) -> VideoInfo:
        try:
            source = path.resolve(strict=True)
            if not source.is_file():
                raise VideoProbeError("Video path must refer to a local file.")
        except (OSError, ValueError) as exc:
            raise VideoProbeError("Video file could not be accessed.") from exc

        try:
            result = subprocess.run(
                [
                    self.executable, "-v", "error", "-of", "json",
                    "-show_streams", "-show_format", "-i", str(source),
                ],
                capture_output=True,
                check=True,
                timeout=self.timeout_seconds,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except FileNotFoundError as exc:
            raise VideoProbeError("ffprobe executable was not found.") from exc
        except subprocess.TimeoutExpired as exc:
            raise VideoProbeError("ffprobe timed out while reading video metadata.") from exc
        except subprocess.CalledProcessError as exc:
            raise VideoProbeError(f"ffprobe could not read the video (exit {exc.returncode}).") from exc
        except OSError as exc:
            raise VideoProbeError("ffprobe could not be started.") from exc

        try:
            return self._parse(source, json.loads(result.stdout))
        except (AttributeError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
            raise VideoProbeError("ffprobe returned invalid metadata.") from exc

    @staticmethod
    def _parse(source: Path, metadata: dict[str, Any]) -> VideoInfo:
        streams = metadata["streams"]
        if not isinstance(streams, list):
            raise TypeError("Expected a list of streams.")
        video = next(
            (
                stream for stream in streams
                if stream.get("codec_type") == "video"
                and not stream.get("disposition", {}).get("attached_pic")
            ),
            None,
        )
        if video is None:
            raise VideoProbeError("The file contains no video stream.")
        width = _positive_int(video.get("width"))
        height = _positive_int(video.get("height"))
        if width is None or height is None:
            raise VideoProbeError("The video stream has no valid dimensions.")

        audio_stream = next(
            (stream for stream in streams if stream.get("codec_type") == "audio"), None
        )
        audio = None
        if audio_stream is not None:
            audio = AudioInfo(
                codec=audio_stream.get("codec_name"),
                sample_rate_hz=_positive_int(audio_stream.get("sample_rate")),
                channels=_positive_int(audio_stream.get("channels")),
            )
        duration = _duration(metadata.get("format", {}).get("duration"))
        if duration is None:
            duration = _duration(video.get("duration"))
        return VideoInfo(
            path=source,
            duration_seconds=duration,
            width=width,
            height=height,
            fps=_frame_rate(video.get("avg_frame_rate")) or _frame_rate(video.get("r_frame_rate")),
            video_codec=video.get("codec_name"),
            audio=audio,
        )
