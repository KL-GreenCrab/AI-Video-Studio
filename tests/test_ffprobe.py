import shutil
import subprocess
from fractions import Fraction

import pytest

from ai_video_studio.core.exceptions import VideoProbeError
from ai_video_studio.domain.video_info import AudioInfo
from ai_video_studio.infrastructure.media.ffprobe import FFprobeReader


@pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe")),
    reason="ffmpeg and ffprobe are needed for the media integration test",
)
@pytest.mark.parametrize("with_audio", [False, True])
def test_reads_generated_video(tmp_path, with_audio):
    source = tmp_path / "video \u0111\u01b0\u1eddng d\u1eabn.mkv"
    command = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=64x48:r=24000/1001"]
    if with_audio:
        command += ["-f", "lavfi", "-i", "sine=sample_rate=48000", "-c:a", "pcm_s16le"]
    subprocess.run(
        [*command, "-t", "1", "-c:v", "ffv1", str(source)],
        check=True,
        capture_output=True,
        timeout=30,
    )
    original = source.read_bytes()

    info = FFprobeReader().read(source)

    assert info.path == source.resolve()
    assert (info.width, info.height, info.fps) == (64, 48, Fraction(24000, 1001))
    assert info.duration_seconds == pytest.approx(1, abs=0.05)
    assert info.video_codec == "ffv1"
    assert info.audio == (AudioInfo("pcm_s16le", 48000, 1) if with_audio else None)
    assert source.read_bytes() == original


@pytest.mark.skipif(not shutil.which("ffprobe"), reason="ffprobe is needed to inspect the file")
def test_rejects_corrupted_file(tmp_path):
    source = tmp_path / "broken.mp4"
    source.write_bytes(b"invalid video")
    with pytest.raises(VideoProbeError, match="could not read the video"):
        FFprobeReader().read(source)


def test_missing_executable(tmp_path):
    source = tmp_path / "clip.mp4"
    source.touch()
    with pytest.raises(VideoProbeError, match="executable was not found"):
        FFprobeReader(executable=tmp_path / "missing-ffprobe.exe").read(source)


def test_missing_source(tmp_path):
    with pytest.raises(VideoProbeError, match="file could not be accessed"):
        FFprobeReader().read(tmp_path / "missing.mp4")


@pytest.mark.parametrize(
    ("stdout", "message"),
    [(b"bad JSON", "invalid metadata"), (b'{"streams": []}', "no video stream")],
)
def test_rejects_invalid_metadata(monkeypatch, tmp_path, stdout, message):
    source = tmp_path / "clip.mp4"
    source.touch()
    monkeypatch.setattr(
        subprocess, "run", lambda *args, **kwargs: subprocess.CompletedProcess(args, 0, stdout)
    )
    with pytest.raises(VideoProbeError, match=message):
        FFprobeReader().read(source)


def test_reports_timeout(monkeypatch, tmp_path):
    source = tmp_path / "clip.mp4"
    source.touch()

    def expire(command, *, timeout, **kwargs):
        assert timeout == 2
        raise subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(subprocess, "run", expire)
    with pytest.raises(VideoProbeError, match="timed out"):
        FFprobeReader(timeout_seconds=2).read(source)
