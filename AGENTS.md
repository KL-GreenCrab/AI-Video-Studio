# Codex instructions — AI Video Studio

Read `docs/PROJECT_CONTEXT.md` and `docs/PROGRESS.md` before planning or editing the project. Treat those documents as the approved project context, not as evidence that code already exists. If a document conflicts with the actual repository, inspect the repository, report the difference, and ask for confirmation before any major change.

## Language and working style
- Communicate with the user in **Vietnamese**; use clear summaries and step-by-step explanations.
- Use **Python 3.12** on Windows 11; target the user's **Cursor editor** (VS Code-compatible) and PowerShell.
- Use modular, object-oriented Python code. Keep UI, orchestration, infrastructure, data models, and utilities separate. Do not put all code in `main.py`.
- For every coding step, present: objective, files changed, code/design rationale, commands to run, expected result, and acceptance criteria. Explain errors and fixes before proceeding.
- Work on **one approved step at a time**; verify the result using user-supplied terminal output where possible. Never claim a command worked on the user's machine unless verified.
- Do not advance to **Phase 2** until all Phase 1 acceptance criteria are demonstrated and the user explicitly approves moving forward.

## Current phase gate
- Phase 1, Step 01 (environment survey): **completed** using information supplied by the user.
- Phase 1, Step 02 (initialize repository and Python project): **Verified**. See `docs/PROGRESS.md` for the workspace checks.
- Phase 1, Step 03 (install and verify baseline dependencies): **Verified**. See `docs/PROGRESS.md` for the workspace checks.
- Phase 1, Step 04 (YAML config manager and tests): **Verified**. See `docs/PROGRESS.md` for the workspace checks.
- Phase 1, Step 05 (logging and app-specific exceptions): **Verified**. See `docs/PROGRESS.md` for the workspace checks.
- Phase 1, Step 06 (environment checker and report): **Verified**. See `docs/PROGRESS.md` for the workspace checks.
- Phase 1, Step 07 (minimal PySide6 window and smoke test): **Verified**. See `docs/PROGRESS.md` for the workspace checks.
- Phase 1, Step 08 (final technical verification and Git milestone): see `docs/PROGRESS.md` and tag `v0.1.0`.
- Phase 2 requires the user's acceptance of Phase 1 and explicit approval to proceed.

## Project engineering rules
- Keep original video intact; never overwrite user input.
- Use `pathlib`, typed interfaces, configuration files (YAML), structured logging, and explicit error handling.
- Separate download, ASR, OCR, text fusion, translation, subtitle editing, video enhancement, and export as independently testable modules.
- Do not install heavy AI packages (PyTorch, PaddleOCR, Faster-Whisper, Transformers, Real-ESRGAN) in Phase 1.
- Prefer short, legally usable test videos; keep real media, model weights, caches, logs, and secrets out of Git.
- Use `pytest`, `ruff`, `pip check`, and smoke tests as appropriate. Do not report tests as passed without running them.
- Treat Douyin download support as best-effort, respecting content rights, site terms, and access restrictions. Do not bypass authentication, DRM, or private-access controls.
- Do not take silent broad actions, install dependencies, or rewrite architecture without presenting the plan and obtaining approval.

## Maintaining context
- Update `docs/PROGRESS.md` when a step is **actually validated**, including evidence, tests, blockers, and the next step.
- Record approved changes to requirements or architecture in `docs/PROJECT_CONTEXT.md`.
- Keep milestones clearly labeled `Planned`, `In progress`, `Verified`, or `Blocked`.

## Graphify — Codebase Knowledge Graph
### 1. Mục đích sử dụng

Sử dụng Graphify để:
- Phân tích cấu trúc mã nguồn Python.
- Xác định quan hệ giữa module, class và function.
- Kiểm tra dependency và đường dẫn thực thi.
- Đánh giá ảnh hưởng trước khi thay đổi kiến trúc hoặc refactor.
- Phát hiện các thành phần có nhiều quan hệ phụ thuộc.

### 2. Khi nào cần sử dụng

Ưu tiên sử dụng Graphify trong các trường hợp:

- Trước khi chỉnh sửa logic liên quan đến nhiều module.
- Trước khi refactor class, function hoặc kiến trúc.
- Khi cần tìm hiểu quan hệ giữa các thành phần chưa quen thuộc.
- Khi debug lỗi liên quan đến nhiều file.
- Sau những thay đổi lớn về cấu trúc dự án.

Không bắt buộc sử dụng Graphify cho:
- Tạo file cấu hình đơn giản.
- Chỉnh sửa README hoặc tài liệu.
- Sửa lỗi nhỏ đã xác định rõ nguyên nhân.
- Những tác vụ không cần phân tích dependency.

### 3. Quy trình sử dụng

1. Kiểm tra đồ thị Graphify đã tồn tại hay chưa.
2. Nếu chưa có và dự án đã có mã nguồn đáng kể, đề xuất tạo đồ thị.
3. Nếu đồ thị đã cũ, cập nhật trước khi sử dụng.
4. Sử dụng `query`, `path` hoặc `explain` tùy theo mục tiêu.
5. Đối chiếu các kết luận quan trọng với mã nguồn thực tế.
6. Chỉ sửa những file cần thiết.
7. Chạy kiểm thử sau khi chỉnh sửa.
8. Cập nhật `docs/PROGRESS.md` sau khi công việc được xác nhận hoàn thành.

### 4. Quy tắc quan trọng

- Graphify là công cụ hỗ trợ phân tích, không phải nguồn thông tin duy nhất.
- Không xem những quan hệ suy luận là sự thật nếu chưa đối chiếu với mã nguồn.
- Không tự động tạo hoặc cập nhật đồ thị trong mọi yêu cầu.
- Không tự ý thay đổi kiến trúc dự án.
- Không đưa video, âm thanh, model AI hoặc dữ liệu nhạy cảm vào Graphify nếu chưa được cho phép.
- Không gửi mã nguồn hoặc tài liệu tới dịch vụ bên ngoài nếu chưa được cho phép.
- Không tự động cài thêm thư viện hoặc công cụ.
- Nếu Graphify không hoạt động, báo lỗi và tiếp tục phân tích mã nguồn trực tiếp khi có thể.

### 5. Quy trình phát triển AI Video Studio

Tuân thủ thứ tự:

**Đọc ngữ cảnh → Xác định bước hiện tại → Phân tích code khi cần → Đề xuất giải pháp → Viết code → Kiểm thử → Báo cáo kết quả → Cập nhật tiến độ.**

Chỉ đánh dấu hoàn thành khi có kết quả kiểm thử thực tế.

Không chuyển sang Giai đoạn 2 khi Giai đoạn 1 chưa được nghiệm thu đầy đủ và người dùng chưa xác nhận.
