import shutil
import subprocess
from fractions import Fraction
from threading import Event
from time import monotonic

import pytest
from PySide6.QtCore import QTimer
from PySide6.QtMultimedia import QAudioBufferOutput, QMediaPlayer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QFileDialog

from ai_video_studio.core.exceptions import VideoProbeError
from ai_video_studio.domain.video_info import AudioInfo, VideoInfo
from ai_video_studio.gui.main_window import MainWindow
from ai_video_studio.infrastructure.media.ffprobe import FFprobeReader


@pytest.fixture
def window(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    widget = MainWindow()
    widget.show()
    yield widget
    if widget._worker is not None:
        widget._worker.wait(6000)
        app.processEvents()
    widget.close()


def test_loading_keeps_gui_responsive_and_displays_metadata(window, monkeypatch, tmp_path):
    source = tmp_path / "video có dấu.mkv"
    release = Event()

    def read(_reader, path):
        assert path == source
        if not release.wait(5):
            raise VideoProbeError("Test did not release the reader.")
        return VideoInfo(path, 2.5, 640, 480, Fraction(25), "ffv1", AudioInfo("pcm", 48000, 2))

    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *_: (str(source), ""))
    monkeypatch.setattr(FFprobeReader, "read", read)
    window._open_button.click()
    try:
        assert not window._open_button.isEnabled()
        assert "Đang đọc" in window._metadata.text()
        timer_fired = Event()
        QTimer.singleShot(0, timer_fired.set)
        QApplication.processEvents()
        assert timer_fired.is_set()
    finally:
        release.set()

    assert window._worker.wait(3000)
    QApplication.processEvents()
    assert window._open_button.isEnabled()
    for value in (source.name, "2.50 giây", "640 × 480", "FPS: 25", "48000 Hz, 2 kênh"):
        assert value in window._metadata.text()


def test_failed_selection_preserves_retry_and_cancel_keeps_display(window, monkeypatch, tmp_path):
    def read(_reader, path):
        raise VideoProbeError("Unreadable video.")

    selections = iter([str(tmp_path / "corrupt.mp4"), ""])
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *_: (next(selections), ""))
    monkeypatch.setattr(FFprobeReader, "read", read)
    window._open_button.click()

    assert window._worker.wait(3000)
    QApplication.processEvents()
    assert window._open_button.isEnabled()
    message = window._metadata.text()
    assert "Không đọc được" in message
    window._open_button.click()
    assert window._metadata.text() == message


def wait_until(condition, timeout_seconds=5):
    deadline = monotonic() + timeout_seconds
    while not condition() and monotonic() < deadline:
        QTest.qWait(20)
    assert condition()


@pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe")),
    reason="ffmpeg and ffprobe are needed for the preview integration test",
)
def test_local_preview_plays_pauses_seeks_and_switches_sources(window, monkeypatch, tmp_path):
    first = tmp_path / "video đỏ.mp4"
    second = tmp_path / "video xanh.mp4"
    broken = tmp_path / "video hỏng.mp4"
    broken.write_bytes(b"invalid video")
    for path, color in [(first, "red"), (second, "blue")]:
        audio_args = (
            ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-c:a", "aac"]
            if path == first else []
        )
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=64x48:r=25",
                *audio_args, "-t", "4", "-c:v", "mpeg4", str(path),
            ],
            capture_output=True,
            check=True,
            timeout=15,
        )

    selections = iter([str(first), "", str(second), str(broken)])
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *_: (next(selections), ""))
    preview = window._preview
    player = preview._player
    audio = QAudioBufferOutput(player)
    decoded_audio = Event()

    def record_audio(buffer):
        if buffer.isValid() and buffer.frameCount() > 0:
            decoded_audio.set()

    audio.audioBufferReceived.connect(record_audio)
    player.setAudioBufferOutput(audio)

    window._open_button.click()
    wait_until(lambda: window._open_button.isEnabled() and preview._play.isEnabled())
    assert player.source().toLocalFile() == first.as_posix()
    assert first.name in window._metadata.text()
    assert "aac, 48000 Hz, 1 kênh" in window._metadata.text()
    preview._play.click()
    wait_until(lambda: player.position() > 0 and player.videoSink().videoFrame().isValid())
    wait_until(decoded_audio.is_set)
    preview._play.click()
    wait_until(lambda: player.playbackState() == QMediaPlayer.PlaybackState.PausedState)
    assert preview._seek.isEnabled()
    preview._seek.setValue(2000)
    wait_until(lambda: abs(player.position() - 2000) <= 100)

    window._open_button.click()
    assert player.source().toLocalFile() == first.as_posix()
    window._open_button.click()
    assert player.source().isEmpty()
    wait_until(lambda: window._open_button.isEnabled() and preview._play.isEnabled())
    assert second.name in window._metadata.text()
    assert "Âm thanh: Không có" in window._metadata.text()
    assert not player.hasAudio()
    assert player.source().toLocalFile() == second.as_posix()
    assert player.playbackState() == QMediaPlayer.PlaybackState.StoppedState

    window._open_button.click()
    wait_until(window._open_button.isEnabled)
    assert player.source().isEmpty()
    assert not preview._play.isEnabled()
    assert "Không đọc được" in window._metadata.text()
