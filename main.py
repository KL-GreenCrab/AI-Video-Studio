"""Launch the AI Video Studio desktop application."""

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch AI Video Studio")
    parser.add_argument(
        "--smoke-test", action="store_true", help="Open and close the window"
    )
    args = parser.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from ai_video_studio.gui.main_window import MainWindow

    app = QApplication([sys.argv[0]])
    window = MainWindow()
    window.show()

    if args.smoke_test:

        def close_window() -> None:
            if not window.isVisible() or not window.close() or window.isVisible():
                app.exit(1)

        QTimer.singleShot(0, close_window)
        QTimer.singleShot(5000, lambda: app.exit(1))

    exit_code = app.exec()
    if args.smoke_test and exit_code == 0:
        print("AI Video Studio window opened and closed successfully")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
