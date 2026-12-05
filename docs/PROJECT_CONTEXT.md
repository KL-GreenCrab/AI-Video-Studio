# AI Video Studio — Project Context

Updated from the user–ChatGPT planning conversation on 2026-11-30. This is a requirements and design handoff; **not** a claim that these components have already been implemented.

## 1. Product goal
Build a **personal Windows 11 desktop app in Python** to process videos mainly sourced from **Douyin** or local files. The app should:
1. Import local video files, or download a supported public video URL (Douyin prioritized).
2. Inspect video/audio metadata and validate the source.
3. Improve video clarity (noise reduction, sharpening, optional AI upscaling).
4. Recognize **Mandarin Chinese** speech primarily, with occasional **English** speech.
5. Recognize Chinese/English on-screen text using OCR (including burned-in Chinese subtitles).
6. Reconcile speech transcription (ASR) and OCR using timestamps and similarity, avoiding duplicates and distinguishing unrelated on-screen captions.
7. Translate Chinese/English content into natural **Vietnamese**, with context and glossary/name consistency.
8. Allow editing of subtitles and timestamps before export.
9. Export an enhanced video and Vietnamese SRT; retain intermediate data for correction and reruns.

## 2. Target outputs
Required:
- `video_enhanced.mp4` — processed video, preserves original audio where appropriate.
- `subtitles_vi.srt` — synchronized Vietnamese subtitle file.
Optional:
- `subtitles_zh.srt` — recognized Chinese/original-language subtitles.
- `video_vi_hardsub.mp4` — video with burned-in Vietnamese subtitles.
- `transcript.json` — ASR, OCR, fusion and translation records.
- `project.json` — job settings, status and references to cached intermediates.

## 3. Scope / decisions
- Desktop app, **PySide6** GUI, Python 3.12 on Windows 11; user works in **Cursor** (VS Code-compatible).
- Typical video resolution is **720p**. Keep original frame rate/audio sync. Default to FFmpeg enhancement. AI upscaling (e.g. Real-ESRGAN) is later/optional, subject to VRAM benchmark.
- Offline-first recognition/processing after model download; internet required to download online videos. Do not assume video links always work.
- Download module: prefer `yt-dlp` and `ffprobe` validation, with manual-import fallback. Third-party downloader websites are fallback for user-led manual operations, not a dependency/API. Follow applicable content rights and access restrictions.
- Speech: investigate `faster-whisper` multilingual models; Chinese prioritized, handle code-switching into English, use VAD and timestamps. Avoid assuming language forcing to `zh` recognizes English correctly.
- OCR: investigate lightweight `PaddleOCR`; sample frames/regions of interest and deduplicate tracked text. Do not OCR every 720p frame by default.
- Translation: pluggable backend; select a model/service after verifying Chinese→Vietnamese quality, memory use and license suitability. NLLB-200 distilled 600M was considered for **research**, but its CC-BY-NC/research limitations require license review before commercial uses.
- Text-fusion engine: preserve ASR/OCR as separate evidence with origin, time ranges, confidence where available, and manual review on conflicts.
- Subtitle format: UTF-8 `.srt`, validate ordering, overlaps, duration and readability; keep original text and translation separately.
- Use workers/background threads for long-running jobs, status/progress, cancellation, caching, structured logs and persistence. Do not block the GUI thread.

## 4. Architecture (planned)
Long-term layers:
- `gui/` — main window, video player, download panel, enhancement panel, subtitle editor, export and progress views.
- `application/` — PipelineManager, JobManager, ProjectManager, ExportManager.
- `domain/` — VideoInfo, SubtitleSegment, OCRResult, TranscriptionResult, ProcessingJob.
- `infrastructure/downloader/` — URL validation and yt-dlp adapter.
- `infrastructure/media/` — ffmpeg, ffprobe, audio and frame extraction, enhancement.
- `infrastructure/ai/` — model management, ASR, OCR, fusion, translation, upscaling.
- `infrastructure/subtitles/` — generation, validation, rendering, SRT exporter.
- `infrastructure/storage/` — project/caching/files.
- `workers/`, `utils/`, `tests/`, `scripts/`, `docs/`, `config/`, `workspace/`.

**Only create necessary modules for the current phase**; do not scaffold all AI modules upfront.

## 5. Phase 1 foundation skeleton (planned for Step 02)
Use the existing project root directly.

```text
AI-Video-Studio/
├── AGENTS.md
├── main.py
├── pyproject.toml
├── README.md
├── .gitignore
├── .env.example
├── config/default.yaml
├── src/ai_video_studio/__init__.py
├── src/ai_video_studio/core/{__init__.py,config_manager.py,exceptions.py}
├── src/ai_video_studio/gui/{__init__.py,main_window.py}
├── src/ai_video_studio/utils/{__init__.py,logger.py,hardware_detector.py,environment_checker.py}
├── scripts/check_environment.py
├── tests/{test_config.py,test_logger.py,test_environment.py}
├── docs/{PROJECT_CONTEXT.md,PROGRESS.md,architecture.md,development.md}
└── workspace/{logs,output}/
```

The tree describes the foundation layout. See `PROGRESS.md` for verified implementation status. Use `.venv` locally and exclude `.venv`, `.git` internals, media/cache/models/secrets from Git.

## 6. Phase 1 steps
01. Survey environment — **Verified**.
02. Initialize Git repository, `.venv`, structure, `.gitignore`, project files — **Verified**.
03. Install lightweight baseline packages (PySide6, pydantic, PyYAML, platformdirs, psutil, pytest, ruff) and check dependencies — **Verified**.
04. Implement YAML config manager with validation — **Verified**.
05. Implement logging, app-specific exceptions — **Verified**.
06. Implement environment/hardware/dependency checker — **Verified**.
07. Build first minimal PySide6 window (no full video player yet) — **Verified**.
08. Run tests, lint, smoke test, create an initial Git commit and tag after successful verification. See `PROGRESS.md` for evidence and acceptance status.

### Phase 1 acceptance gate
- Python 3.12 virtual environment works from the project root.
- Git initialized, `.gitignore` correct, first commit/tag created.
- FFmpeg and ffprobe accessible; system report captures GPU and RAM.
- Baseline Python packages installed with `pip check` clean.
- YAML config manager validated by tests.
- Logging and exception handling work.
- Environment checker produces a report.
- PySide6 main window opens/closes successfully.
- `pytest` and `ruff` pass; user supplies evidence.
- User explicitly confirms permission to move to Phase 2.

## 7. Phase 2 and remaining phases
2. PySide6 input GUI and video preview/metadata. The user accepted Phase 1 and approved the metadata step on 2026-12-05. Start with a standalone ffprobe adapter and typed `VideoInfo`, followed by background metadata loading in the GUI, then Qt Multimedia preview on Windows.
3. Douyin download manager.
4. Chinese/English speech recognition and OCR.
5. ASR/OCR text fusion, contextual translation, SRT generator/editor.
6. FFmpeg enhancement and video export; optional later AI upscaling.
7. Integrate pipeline, job queue, cache, progress and recovery.
8. Benchmark, test, document and package Windows application.

## 8. Quality and safety
- Push to GitHub after completing a phase or when an exceptional situation calls for an additional backup.
- Never overwrite source videos or leak local credentials into logs/repository.
- Validate downloaded files and URLs; maintain proper access permissions and content usage rights.
- Test models and CUDA/runtime versions against GTX 1650 4 GB before selecting heavy model settings.
- Keep subtitle changes editable/reproducible; original and translated transcripts separate.
- No claims of accuracy, download success, or performance without local tests.
