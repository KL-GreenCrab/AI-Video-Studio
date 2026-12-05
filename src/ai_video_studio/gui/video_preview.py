"""Qt Multimedia preview for an already validated local video."""

from pathlib import Path

from PySide6.QtCore import QSignalBlocker, Qt, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QVideoFrame
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class VideoPreview(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._player = QMediaPlayer(self)
        self._audio = QAudioOutput(self)
        self._player.setAudioOutput(self._audio)

        video = QVideoWidget(self)
        video.setMinimumHeight(220)
        self._player.setVideoOutput(video)

        self._play = QPushButton("Phát", self)
        self._play.clicked.connect(self._toggle_playback)
        self._seek = QSlider(Qt.Orientation.Horizontal, self)
        self._seek.setAccessibleName("Vị trí phát")
        self._seek.setTracking(False)
        self._seek.valueChanged.connect(self._player.setPosition)
        self._status = QLabel("", self)
        self._status.setWordWrap(True)

        controls = QHBoxLayout()
        controls.addWidget(self._play)
        controls.addWidget(self._seek)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(video, 1)
        layout.addLayout(controls)
        layout.addWidget(self._status)

        self._player.mediaStatusChanged.connect(self._update_controls)
        self._player.seekableChanged.connect(self._update_controls)
        self._player.playbackStateChanged.connect(self._update_controls)
        self._player.durationChanged.connect(self._set_duration)
        self._player.positionChanged.connect(self._set_position)
        self._player.errorOccurred.connect(self._show_error)
        self._update_controls()

    def set_video(self, path: Path | None) -> None:
        self._status.clear()
        source = QUrl.fromLocalFile(str(path)) if path is not None else QUrl()
        self._player.setSource(source)
        self._player.videoSink().setVideoFrame(QVideoFrame())
        self._update_controls()

    def _toggle_playback(self) -> None:
        if self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self._player.pause()
        else:
            self._player.play()

    def _update_controls(self) -> None:
        status = self._player.mediaStatus()
        ready = status not in (
            QMediaPlayer.MediaStatus.NoMedia,
            QMediaPlayer.MediaStatus.LoadingMedia,
            QMediaPlayer.MediaStatus.InvalidMedia,
        ) and self._player.error() == QMediaPlayer.Error.NoError
        playing = self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        self._play.setText("Tạm dừng" if playing else "Phát")
        self._play.setEnabled(ready)
        self._seek.setEnabled(ready and self._player.isSeekable() and self._seek.maximum() > 0)

    def _set_duration(self, duration: int) -> None:
        with QSignalBlocker(self._seek):
            self._seek.setRange(0, min(duration, 2_147_483_647))
        self._update_controls()

    def _set_position(self, position: int) -> None:
        if not self._seek.isSliderDown():
            with QSignalBlocker(self._seek):
                self._seek.setValue(min(position, self._seek.maximum()))

    def _show_error(self, _error: QMediaPlayer.Error, _message: str) -> None:
        self._status.setText("Không thể phát xem trước video này.")
        self._update_controls()
