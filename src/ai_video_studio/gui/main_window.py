"""Minimal desktop window for AI Video Studio."""

from PySide6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("AI Video Studio")
        self.resize(640, 400)

        content = QWidget(self)
        layout = QVBoxLayout(content)
        layout.addStretch()

        close_button = QPushButton("Đóng", content)
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)
        self.setCentralWidget(content)
