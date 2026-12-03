# AI Video Studio

AI Video Studio is a Windows desktop project for video processing and Vietnamese subtitles. The Phase 1 build provides a minimal PySide6 window, YAML configuration, logging, and an environment report.

## Install and run

Use Windows 11 and Python 3.12. Install FFmpeg and ffprobe and make both available on `PATH` to pass the environment checks.

From the cloned project root in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -B main.py
```

The last command opens the AI Video Studio window. Use **Đóng** or the title-bar close button to exit. See [Development](docs/development.md) for the automated smoke test and [Progress](docs/PROGRESS.md) for the active step.
