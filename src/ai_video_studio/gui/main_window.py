"""Desktop window for local video selection and metadata."""

from pathlib import Path

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ai_video_studio.domain.video_info import VideoInfo
from ai_video_studio.gui.metadata_worker import MetadataWorker
from ai_video_studio.gui.video_preview import VideoPreview


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("AI Video Studio")
        self.resize(720, 540)
        self._worker: MetadataWorker | None = None
        self._close_pending = False

        content = QWidget(self)
        layout = QVBoxLayout(content)
        self._open_button = QPushButton("Mở video", content)
        self._open_button.clicked.connect(self._open_video)
        layout.addWidget(self._open_button)

        self._metadata = QLabel("", content)
        self._metadata.setTextFormat(Qt.TextFormat.PlainText)
        self._metadata.setWordWrap(True)
        layout.addWidget(self._metadata)
        self._preview = VideoPreview(content)
        layout.addWidget(self._preview, 1)

        close_button = QPushButton("Đóng", content)
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)
        self.setCentralWidget(content)

    @Slot()
    def _open_video(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self, "Mở video", "", "Video (*.mp4 *.mkv *.mov *.avi *.webm *.m4v);;Tất cả tệp (*)"
        )
        if not filename:
            return

        self._preview.set_video(None)
        self._metadata.setText("Đang đọc thông tin video…")
        self._open_button.setEnabled(False)
        self._worker = MetadataWorker(Path(filename), self)
        self._worker.loaded.connect(self._show_metadata)
        self._worker.failed.connect(self._show_error)
        self._worker.finished.connect(self._finish_loading)
        self._worker.finished.connect(self._worker.deleteLater)
        self._worker.start()

    @Slot(object)
    def _show_metadata(self, info: VideoInfo) -> None:
        if self._close_pending:
            return
        self._preview.set_video(info.path)
        unknown = "Không rõ"
        duration = (
            f"{info.duration_seconds:.2f} giây" if info.duration_seconds is not None else unknown
        )
        fps = f"{float(info.fps):.3f}".rstrip("0").rstrip(".") if info.fps is not None else unknown
        audio = "Không có"
        if info.audio is not None:
            audio = info.audio.codec or unknown
            if info.audio.sample_rate_hz is not None:
                audio += f", {info.audio.sample_rate_hz} Hz"
            if info.audio.channels is not None:
                audio += f", {info.audio.channels} kênh"

        self._metadata.setText(
            f"{info.path.name}\n"
            f"Thời lượng: {duration}\n"
            f"Độ phân giải: {info.width} × {info.height}\n"
            f"FPS: {fps}\n"
            f"Âm thanh: {audio}"
        )

    @Slot()
    def _show_error(self) -> None:
        self._metadata.setText("Không đọc được thông tin video. Hãy kiểm tra tệp và ffprobe.")

    @Slot()
    def _finish_loading(self) -> None:
        self._worker = None
        self._open_button.setEnabled(True)
        if self._close_pending:
            self.close()

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._worker is not None:
            self._close_pending = True
            event.ignore()
            return
        self._preview.set_video(None)
        super().closeEvent(event)
