# AI Video Studio — Progress & Evidence

Last updated: 2026-12-05 (Phase 2 preview workspace checks).

## Current status
- **Latest completed phase:** Phase 2 — Local video input, metadata and preview.
- **Verified:** Steps 01–07 — Environment survey, project initialization, baseline dependencies, YAML configuration, logging and exceptions, environment reporting, and minimal desktop window.
- **Phase 1 acceptance:** The user accepted Phase 1 and explicitly approved the first Phase 2 step on 2026-12-05.
- **Phase 2:** All three implementation steps are Verified in the Windows workspace. The user confirmed Phase 2 completion on 2026-12-05.

## Verified environment (from user-reported command output)
| Item | Result |
|---|---|
| OS | Windows 11 (user context) |
| Python launcher | Python 3.12 installation for the current Windows user |
| Python | 3.12.10 |
| Git | 2.45.1.windows.1 |
| GPU | NVIDIA GeForce GTX 1650, 4096 MiB VRAM |
| NVIDIA driver | 592.00 |
| `nvidia-smi` CUDA version | 13.1 (driver capability; CUDA toolkit NOT verified) |
| RAM | 17,008,988,160 bytes (~15.84 GiB) |
| FFmpeg | 9.1 full build by gyan.dev — working |
| ffprobe | 9.1 full build by gyan.dev — working |
| Editor | Cursor editor |
| `code --version` | `1.0.0`, build `53b99ce608cba35127ae3a050c1738a959750860`, x64 |
| Working folder | Project root |

## Step 02 evidence — Verified on 2026-11-30
- Reused the existing Git repository and `.venv`. Git reported `No commits yet on master`. The initial commit and tag remain part of Step 08.
- Both the base interpreter and `.venv` reported Python 3.12.1 in this workspace check. Step 01 records the previously reported 3.12.10. Python 3.12.1 satisfies the Step 02 requirement.
- Added project metadata, a smoke-check entry point, setup notes, a YAML scaffold, and module/script/test placeholders. Extended `.gitignore` for local media, caches and logs.
- `python -B main.py` printed `AI Video Studio - project skeleton ready`. Standard-library checks confirmed the virtual environment, TOML metadata, directory layout and Python syntax.
- `python -B -m pip check` reported `No broken requirements found.` This check ran before installing the Step 03 packages.
- `git check-ignore` matched representative local media, model, log, cache, workspace, virtual-environment and secret paths. `.env.example` remained visible to Git.

## Step 03 evidence — Verified on 2026-12-01
- Installed from PyPI into the existing Python 3.12.1 virtual environment using `python -m pip install --only-binary=:all: PySide6 pydantic PyYAML platformdirs psutil pytest ruff`.
- Installed versions: PySide6 6.12.1, pydantic 2.14.4, PyYAML 6.0.4, platformdirs 4.14.9, psutil 7.2.2, pytest 9.2.0, ruff 0.17.6.
- `python -m pip check` reported `No broken requirements found.` The smoke check imported QtWidgets, parsed YAML and validated the result with pydantic, resolved a cache path, and read RAM information.
- `python -m pytest --version` confirmed the runner starts. `python -m ruff check --no-cache main.py src scripts tests` reported `All checks passed!`
- The sandbox install initially could not resolve PySide6. The approved PyPI retry completed successfully.

## Step 04 evidence — Verified on 2026-12-01
- Added a YAML reader and typed path validation for log and output directories. Relative values resolve from the project root, and loading does not create directories.
- With `src` on `PYTHONPATH`, `python -B -m pytest -q -p no:cacheprovider tests` reported `10 passed`. Coverage includes default and custom files, paths, and invalid data.
- After fixing two import formatting findings, `python -B -m ruff check --no-cache main.py src scripts tests` reported `All checks passed!` and `python -B -m pip check` reported `No broken requirements found.`

## Step 05 evidence — Verified on 2026-12-01
- Added UTF-8 JSON Lines file logging and a shared application exception hierarchy. Existing configuration exception imports and `ValueError` handling remain compatible.
- With `src` on `PYTHONPATH`, `python -B -m pytest -q -p no:cacheprovider tests` reported `13 passed`. Tests cover UTF-8 records, level filtering, repeated setup, failed destination setup, and configuration error compatibility.
- Ruff reported `All checks passed!` and `pip check` reported `No broken requirements found.`

## Step 06 evidence — Verified on 2026-12-02
- `python -B scripts/check_environment.py` emitted valid JSON with `ready: true` and exited 0. The report found Windows 11, Python 3.12.1 in the virtual environment, 17,008,988,160 bytes of RAM, NVIDIA GeForce GTX 1650 with 4096 MiB VRAM and driver 592.00, FFmpeg and ffprobe 9.1, and all seven baseline packages. The report also ran from a different working directory.
- `pytest` reported `16 passed`, including checks for missing tools or packages, timeout, multiple GPU entries and malformed GPU output. Ruff and `pip check` passed.

## Step 07 evidence — Verified on 2026-12-03
- Added a minimal PySide6 main window and connected it to the normal `main.py` entry point.
- `python -B main.py --smoke-test` opened and closed the window and exited 0 with both the offscreen and native Windows Qt backends.
- With `src` on `PYTHONPATH`, pytest reported `16 passed`. Ruff reported `All checks passed!` and `pip check` reported `No broken requirements found.`

## Step 08 evidence — Technical verification on 2026-12-03
- With `src` on `PYTHONPATH`, `python -B -m pytest -q -p no:cacheprovider tests` reported `16 passed`, including YAML validation and logging/error tests.
- `python -B -m ruff check --no-cache main.py src scripts tests` and `python -B -m pip check` passed.
- `python -B scripts/check_environment.py` returned `ready: true` with Python 3.12.1 in `.venv`, FFmpeg and ffprobe 9.1, 17,008,988,160 bytes of RAM, and a GTX 1650 with 4096 MiB VRAM.
- `python -B main.py --smoke-test` passed offscreen. The native Windows backend also passed in Step 07 on the same GUI code.
- `git check-ignore` confirmed the sample virtual environment, workspace, model, cache, log, secret, and media paths were ignored. The Git milestone for this foundation snapshot is `v0.1.0`.

## Public repository preparation — Verified on 2026-12-03
- Declared the five runtime packages and the two development tools in `pyproject.toml`. Updated installation instructions in the README and development guide.
- Installed from `pip install -e '.[dev]'` in a new Python 3.12 virtual environment. Without setting `PYTHONPATH`, pytest reported `16 passed`, Ruff and `pip check` passed, the environment report returned `ready: true`, and the offscreen GUI smoke test passed.

## Phase 2 step 01 — Local video metadata — Verified on 2026-12-05

- Added `domain/video_info.py` and `infrastructure/media/ffprobe.py` with `VideoProbeError` in `core/exceptions.py`. The reader returns metadata for the first non-cover video stream and first audio stream, when available.
- With `src` on `PYTHONPATH`, `python -B -m pytest -q -p no:cacheprovider tests` reported `24 passed`. The cases include real ffprobe runs on generated video with and without audio, a Unicode path with spaces, source preservation, and a corrupt file, plus missing file/tool, timeout and invalid metadata.
- `python -B -m ruff check --no-cache main.py src scripts tests` and `python -B -m pip check` passed. `python -B main.py --smoke-test` opened and closed the window using the offscreen Qt backend.
- No blockers for the metadata step. The next planned step is GUI file selection and background metadata loading.

## Phase 2 step 02 — GUI video selection and background metadata — Verified on 2026-12-05

- Added a video file picker and metadata display in `gui/main_window.py`, with a Qt worker in `gui/metadata_worker.py` calling the existing reader. One request runs at a time. A close request during reading takes effect when the worker finishes.
- With `src` on `PYTHONPATH`, `python -B -m pytest -q -p no:cacheprovider tests` reported `26 passed`. GUI tests use a simulated picker and reader to exercise event processing during a pending read, metadata display, recovery after a read error, and cancel behavior. The existing media tests still exercise real ffprobe.
- Ruff and `pip check` passed. `python -B main.py --smoke-test` passed with the default Qt backend and offscreen. The native file picker was not exercised interactively.
- No blockers for this step. The next planned step is Qt Multimedia preview on Windows.

## Phase 2 step 03 — Qt Multimedia preview — Verified on 2026-12-05

- Added a preview widget in `gui/video_preview.py` and linked it to successful metadata reads in `gui/main_window.py`. Playback starts on demand. Selecting a new file clears the previous source and frame while its metadata loads. Cancelling the picker keeps the current source.
- With `src` on `PYTHONPATH`, `python -B -m pytest -q -p no:cacheprovider tests` reported `27 passed`. The preview integration test used two generated MP4 clips with Unicode names, real ffprobe and Qt Multimedia, and a simulated picker. It verified frame decoding, play, pause, seek, source/metadata synchronization, picker cancellation, and a corrupt-file transition.
- Extended the preview integration test with an AAC audio track and a silent second clip. Qt emitted a nonempty decoded audio buffer. The metadata showed AAC, 48 kHz and one channel, then showed no audio after switching files. The full suite still reported `27 passed`.
- Ruff, `pip check`, and the default and offscreen `python -B main.py --smoke-test` passed. Native file-picker interaction and audible speaker output remain for manual acceptance.
- The user confirmed Phase 2 completion on 2026-12-05 and requested the Phase 2 commit and GitHub push before Phase 3. No separate manual test log was supplied.

## Not yet verified / not performed
- Any real download, video processing, ASR, OCR, translation or export.

## Phase 1 task checklist
- [x] Step 01 — Survey Python, Git, FFmpeg, ffprobe, GPU, RAM, editor.
- [x] Step 02 — Initialize repo, `.venv`, folders and `.gitignore`; confirm results.
- [x] Step 03 — Install and verify baseline dependencies.
- [x] Step 04 — Config manager and tests.
- [x] Step 05 — Logging/exceptions and tests.
- [x] Step 06 — Environment checker and report.
- [x] Step 07 — Minimal GUI and smoke test.
- [x] Step 08 — Final technical checks and Git milestone `v0.1.0`.
- [x] User acceptance of Phase 1 and explicit authorization to start Phase 2.

## Next interaction with Codex
Publish the Phase 2 milestone on the existing GitHub branch. The next planned phase is the Douyin download manager.

## How to update this file
When a step passes on the user's machine, record:
- Date and step name.
- Files changed / Git commit if any.
- Command(s) run and relevant successful output.
- Any unresolved blockers.
- Next authorized step.
