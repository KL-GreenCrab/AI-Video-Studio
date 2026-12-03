# Development

Use Cursor and PowerShell at the project root with a Python 3.12 virtual environment. See the [README](../README.md) for the desktop launch command and [progress](PROGRESS.md) for the active step.

Run the desktop smoke test from PowerShell. It opens and closes the window automatically.

```powershell
.\.venv\Scripts\python.exe -B main.py --smoke-test
```

Run the environment report from PowerShell:

```powershell
.\.venv\Scripts\python.exe -B scripts/check_environment.py
```

The command prints JSON with Windows, Python, RAM, NVIDIA GPU, media tools, and package versions. Exit code 0 means the required checks passed. Exit code 1 means at least one required check failed. NVIDIA GPU detection is optional and any detection error is included in the report.
