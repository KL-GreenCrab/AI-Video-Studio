"""Run the synchronous media reader outside the GUI thread."""

import logging
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from ai_video_studio.core.exceptions import VideoProbeError
from ai_video_studio.infrastructure.media.ffprobe import FFprobeReader

logger = logging.getLogger(__name__)


class MetadataWorker(QThread):
    loaded = Signal(object)
    failed = Signal()

    def __init__(self, path: Path, parent=None) -> None:
        super().__init__(parent)
        self.path = path

    def run(self) -> None:
        try:
            info = FFprobeReader().read(self.path)
        except VideoProbeError as exc:
            logger.warning("Could not read video metadata: %s", exc)
            self.failed.emit()
        else:
            self.loaded.emit(info)
