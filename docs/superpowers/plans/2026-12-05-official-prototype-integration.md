# Official Prototype Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Tích hợp đủ 14 màn chính thức vào ứng dụng SLR Engine, giữ nghiệp vụ thật và hình thức prototype đã duyệt.

**Architecture:** Giữ Streamlit, SQLite và worker. Dùng component v2 cho menu/điều hướng; widget và container Streamlit giữ quyền quản lý form và dữ liệu. Lớp `ui/mac` cung cấp tài nguyên offline, trạng thái ngữ cảnh, khung cửa sổ và các điểm nhấn tái sử dụng; không nhúng HTML demo thành giao diện nghiệp vụ.

**Tech Stack:** Python >=3.11, Streamlit hiện cài 1.68.0, SQLite, pytest, Playwright; giữ dependency và lockfile hiện hành trừ khi có lý do được ghi rõ.

**Spec:** `docs/superpowers/specs/2026-12-05-official-prototype-integration-design.md` (người dùng đã duyệt).

## Global Constraints

- “Toàn bộ 14 màn được áp dụng cùng khung giao diện, font tiếng Việt, menu header quản lý dự án/protocol, sidebar các giai đoạn, thanh cuộn Macintosh, pattern và ghi chú/trợ giúp theo prototype.”
- “Giao diện mặc định khi chạy `scripts/start.ps1` là giao diện tích hợp, không phải một trang demo riêng.”
- “Native Streamlit widget giữ vai trò nhập liệu và gửi lệnh khi đáp ứng được giao diện; component v2 dùng cho menu/điều hướng hoặc điều khiển cần tùy biến, nhận dữ liệu có cấu trúc và trả sự kiện cho Python.”
- “Không tự lưu form đang sửa khi chuyển ngữ cảnh; báo rõ việc cần lưu nếu có thể mất thay đổi.”
- “Không dựng thanh cuộn trang trí.”
- “Không di chuyển/xóa dữ liệu người dùng, không reset DB để phù hợp demo.”
- “Tài nguyên phải được khai báo package data và có trong bản cài ZIP; không phụ thuộc thư mục `tmp/` hoặc prototype export lúc chạy.”
- Chỉ dùng dữ liệu tổng hợp/fixture trong nghiệm thu; không push, phát hành hoặc sửa dự án Stitch trong kế hoạch này.

## Review Focus

1. Tên dự án, paper, model output chứa HTML/script hoặc tiếng Việt dài: hiển thị nguyên văn an toàn, không thực thi; Task 3 và 4 có E2E.
2. Chuyển giữa hai dự án hoặc protocol khi form còn dữ liệu: không lẫn lựa chọn, file tải xuống, quyết định và draft; có thông báo trước thao tác chuyển; Task 2 và 3 kiểm tra.
3. Event component bị phát lại sau rerun: không tạo dự án hay gửi lệnh hai lần; ID ngoài phạm vi bị từ chối; Task 2 kiểm tra reducer, Task 3 kiểm tra rerun.
4. Vùng cuộn ở cửa sổ thấp/hẹp và widget bảng/PDF: điều khiển cuối form vẫn tới được bằng chuột và bàn phím; Task 4 và 5 kiểm tra.
5. Bản cài thiếu font hoặc phụ thuộc CDN: chạy offline vẫn đủ font tiếng Việt và giao diện; Task 1 kiểm tra tài nguyên, Task 5 kiểm tra archive và mạng.

## File map và các giao diện dùng chung

- `ui/mac/theme.py`, `styles.css`, `fonts/`: đọc asset, CSS, token và font offline.
- `ui/mac/context.py`: dữ liệu trạng thái có kiểu và xác minh lựa chọn; không gọi DB hoặc Streamlit.
- `ui/mac/header.py`, `components.py`: component header và navigation; chỉ trả sự kiện có cấu trúc, không gọi workflow trong JavaScript.
- `ui/mac/shell.py`: container khung, các cột và nội dung cuộn bằng Streamlit; heading/note/help có escape.
- `ui/mac/screens.py`: registry tên, mã SCR-00..13, pattern, nội dung trợ giúp ứng dụng; không chứa số liệu mẫu.
- `ui/app.py`: gọi DB, xử lý sự kiện header, dialog tạo dự án, ngữ cảnh và dispatch màn; giữ các nhánh nghiệp vụ hiện có.
- `ui/panels.py`: áp dụng nhóm/heading/note của giao diện cho panel hiện có; không thay API workflow.
- `tests/unit/ui/`, `tests/e2e/`: kiểm chứng ngữ cảnh, tài nguyên, bảo toàn nghiệp vụ và hình thức.

Thư mục `src/slr_engine/` được lược trong các đường dẫn `ui/` trên. Không tách lại toàn bộ `app.py`/`panels.py` trong đợt này; thêm helper theo trách nhiệm khi một bước cụ thể cần nó.

### Task 1: Tài nguyên offline và thành phần thị giác

**Files:** Modify `src/slr_engine/ui/mac/theme.py`, `styles.css`, `shell.py`, `pyproject.toml`, `.streamlit/config.toml`; create `src/slr_engine/ui/mac/fonts/ChiKareGo2SLR.ttf`, `FindersKeepersSLR.ttf`, `FONT-NOTICE.txt`; test `tests/unit/ui/test_mac_assets.py`.

**Interfaces:** `theme.py` produces `mac_styles() -> str` and keeps `load_mac_theme() -> None`. `shell.py` produces `render_screen_heading(title: str, *, pattern: str, help_text: str) -> None` and `render_note(text: str, *, tone: str = "info") -> None`. Tone accepts only `info`, `warning`, `success`; pattern accepts `teal`, `lavender`, `sand`.

- [ ] **Step 1 — RED:** Add `test_mac_styles_embeds_distributable_fonts`, asserting both font family names, data font URLs, no `https://` resource dependency, and nonempty bundled files/notice. Add `test_mac_copy_is_escaped`, passing `<script>alert(1)</script>` and checking rendered HTML contains `&lt;script&gt;` and no executable script tag; invalid tone/pattern raises `ValueError`.
- [ ] **Step 2:** Run `.venv/Scripts/python.exe -m pytest tests/unit/ui/test_mac_assets.py -q`; observe failure because new interfaces/assets do not exist.
- [ ] **Step 3 — GREEN:** Copy only approved derivative TTFs and notice from `tmp/stitch-slr-design/fonts/` into package-owned `fonts/`. Inline font bytes from package resources, implement escaped heading/note/help HTML, and apply prototype tokens: white workspace, pixel fonts, 1px rules, square controls, lavender scrollbar, teal/lavender/sand pattern tiles, yellow/rose/mint notes. Keep long text selectable. Add fonts to setuptools package data. Update `.streamlit/config.toml` to match neutral/pattern desktop instead of the current solid teal surface.
- [ ] **Step 4:** Run Task 1 tests; expect PASS. Verify fonts render stacked Vietnamese marks in the later real-browser captures, not merely by testing family names.
- [ ] **Step 5:** Commit only Task 1 files: `feat: add offline Macintosh prototype theme assets`.

### Task 2: Ngữ cảnh và hợp đồng menu

**Files:** Create `src/slr_engine/ui/mac/context.py`, `header.py`; modify `components.py`; test `tests/unit/ui/test_mac_context.py`.

**Interfaces:** In `context.py`, define frozen `WorkspaceContext(project_id: str | None, protocol_id: str | None, screen: str)` and `HeaderEvent(event_id: str, action: str, value: str | None)`. `resolve_context(project_protocols: dict[str, list[str]], current: WorkspaceContext) -> WorkspaceContext` validates project ownership and approved protocol membership, selects first valid project/protocol when previous selection is unavailable, and selects SCR-00 if no projects. `apply_header_event(current: WorkspaceContext, event: HeaderEvent, project_protocols: dict[str, list[str]], consumed_event_id: str | None) -> tuple[WorkspaceContext, str | None, bool]` returns next context, consumed ID and whether to open the create dialog. Actions: `project`, `protocol`, `screen`, `create_project`; invalid input raises `ValueError`; repeated IDs are a no-op. `header.py` produces `render_header(projects: list[dict], protocols: list[dict], context: WorkspaceContext, *, key: str) -> HeaderEvent | None`; dictionaries contain only validated ID/label data. Keep `render_navigation` as the sidebar selection API, adding an explicit selected argument so Python is authoritative.

- [ ] **Step 1 — RED:** Add tests named `test_empty_projects_show_scr00`, `test_switch_project_drops_foreign_protocol`, `test_unapproved_or_foreign_protocol_is_rejected`, `test_unknown_screen_is_rejected`, `test_replayed_create_event_is_noop`, `test_removed_selection_falls_back_to_current_store`. Assert selected IDs always belong to the supplied DB-derived mapping; `screen` is one of `00`..`13`; first accepted create event returns `True`, replay returns `False`.
- [ ] **Step 2:** Run `.venv/Scripts/python.exe -m pytest tests/unit/ui/test_mac_context.py -q`; observe RED.
- [ ] **Step 3 — GREEN:** Implement pure context functions and structured v2 header component. Display Dự án and Protocol menus with current checkmark, actual project/protocol labels, create command and link to Protocol. Use `textContent` for dynamic values; embed approved fonts in component CSS. Support click, Enter/Space, Up/Down, Escape, outside dismissal and visible focus. Show the warning about saving edits inside project/protocol menus before the switch options. Emit unique event IDs; no workflow calls or browser-only data storage.
- [ ] **Step 4:** Run Task 1 and Task 2 unit tests; expect PASS. Browser keyboard and replay checks occur against the actual app in Task 3.
- [ ] **Step 5:** Commit only Task 2 files: `feat: add validated workspace header and context`.

### Task 3: Tích hợp khung, dialog và điều hướng vào ứng dụng thật

**Files:** Modify `src/slr_engine/ui/app.py`, `ui/mac/shell.py`, `components.py`, `styles.css`; create `tests/e2e/test_official_workspace.py`; update `tests/e2e/test_mac_shell.py`, `test_acceptance_ui.py` as existing selectors/heading placement changes.

**Interfaces:** Consume Task 2 context/event functions. `shell.py` adds `workspace_columns() -> tuple[DeltaGenerator, DeltaGenerator]` for navigation/content and retains a fixed app-owned `mac-window` keyed container. The top header is outside content scrolling. Main uses one DB-backed selection context and validates it before dispatching existing branches; no changes to workflow signatures.

- [ ] **Step 1 — RED:** Add `test_header_create_project_persists_once`, `test_header_switches_project_and_protocol`, `test_header_keyboard_navigation`, `test_context_switch_does_not_reuse_other_project_inputs`. Seed two projects with disjoint approved protocols in `isolated_data_dir`; also include a project with no approved protocol. Assert project creation survives reload with exactly one DB row after reruns, menu exposes only selected project's approved protocols, unapproved context shows gating message, and stale prepared export/packet cannot appear in another context. Verify warning text is visible before choosing a different context.
- [ ] **Step 2:** Run `.venv/Scripts/python.exe -m pytest tests/e2e/test_official_workspace.py -q`; observe failures on missing header behavior.
- [ ] **Step 3 — GREEN:** Replace sidebar project/create/protocol controls with the header and `st.dialog` create form. Use `create_project` errors as real feedback. Persist selected project/protocol/screen in Python session state, consume event before rerun, and revalidate membership on each run. Keep a unique widget namespace per project/protocol and separate uncommitted form values across contexts; do not silently save drafts. Rebind existing global transient values such as prepared export, packet and selection to their owning IDs before use. Keep menu trigger event keys stable and prevent pending component state from overriding newer Python state.
- [ ] **Step 4:** Put header, navigation and native widget content into the common fixed window; keep native Streamlit containers responsible for content and scrolling. Style actual scrollable content through app-owned container keys; use scrollbar CSS for arrows, dotted track and lavender thumb where Chromium supports it. Do not add fake overlays or inject JS into host DOM. Verify a real scroll reaches a bottom control and has no accidental second page scroll. If supported APIs cannot achieve a mandatory detail, record evidence and bring that specific conflict back before changing architecture.
- [ ] **Step 5:** Run Task 1/2 tests and new workspace E2E plus existing `test_create_project_and_reload`, navigation smoke and script-injection test; update assertions for intentional heading/menu changes, retaining DB persistence and no-script assertions. Expect PASS, including Enter/Space selection, Escape and aria-current on the selected stage.
- [ ] **Step 6:** Commit only Task 3 files: `feat: integrate official workspace navigation with live data`.

### Task 4: Áp dụng đủ 14 màn và các trạng thái thực

**Files:** Create `src/slr_engine/ui/mac/screens.py`; modify `ui/app.py`, `ui/panels.py`, `ui/mac/styles.css`, `shell.py`; extend `tests/e2e/test_official_workspace.py` and add `tests/unit/ui/test_mac_screens.py`.

**Interfaces:** `screens.py` defines frozen `ScreenSpec(code: str, title: str, pattern: str, help_text: str)` and `SCREENS: dict[str, ScreenSpec]`, mapping UI stage labels to SCR-01..13 plus a project entry for SCR-00. `get_screen(stage: str | None) -> ScreenSpec` returns project entry for `None`, rejects unknown stages. Consume Task 1 heading/note interfaces. Keep existing `panels.py` function names and all existing DB/workflow call contracts unchanged.

- [ ] **Step 1 — RED:** Add `test_registry_covers_fourteen_official_screens`, asserting codes equal `{f'{n:02}' for n in range(14)}`, unique titles and only approved pattern names. Extend `test_all_official_screens_render_live_state` to iterate all stages and assert a matching screen heading, active navigation, no `stException`, and corresponding real empty/seeded content rather than prototype fixture counts/names.
- [ ] **Step 2:** Run registry test and the new E2E; observe RED for missing metadata/new screen presentation.
- [ ] **Step 3 — GREEN:** Apply screen headings, pattern tiles and relevant help text to every existing branch, including no-project state. Group existing forms/tables like their matching prototype. Keep all real capabilities including AI evaluation, retrieval/reranking/graph features present in the current code even if prototype lacks them. Add semantic notes to actual warning/success/instruction conditions; keep dynamic text escaped. Do not copy demo PDF URLs, counts, papers or users.
- [ ] **Step 4:** Add `test_stale_and_readiness_notes_use_real_state` with fixture changes to a confirmed input, and assert stale state and export gating still follow workflows. Add `test_long_vietnamese_untrusted_content_is_preserved` with a long accented title containing `<script>`; assert no dialog/script execution, readable text, no whole-page overflow and a reachable final control after scrolling. At 1440×1000, 1280×800 and 1024×768 assert sidebar remains usable, menus stay in bounds and no fields/buttons are clipped by the window. Tables may scroll within their own region.
- [ ] **Step 5:** Run `.venv/Scripts/python.exe -m pytest tests/unit/ui tests/e2e/test_official_workspace.py tests/e2e/test_mac_shell.py -q`; expect PASS. Capture SCR-00 plus 13 seeded stages at 1440×1000 into `artifacts/test-runs/20261205/prototype-integration/`; inspect against exported prototype and fix visible drift before claiming fidelity.
- [ ] **Step 6:** Commit only Task 4 files: `feat: apply official screen layouts across research workflows`.

### Task 5: Nghiệm thu, đóng gói và hướng dẫn

**Files:** Extend `tests/e2e/test_official_workspace.py` and relevant existing acceptance tests; modify `scripts/package.ps1`; update `README.md`, `docs/README.md`; create `docs/acceptance/2026-12-05-official-prototype-integration.md` and `tests/unit/ui/test_mac_distribution.py`.

**Interfaces:** Consume the existing isolated app/worker fixture in `tests/support/processes.py`, existing workflow fixtures and packaging entry point. No new runtime API or data migration.

- [ ] **Step 1 — RED:** Add `test_official_assets_are_packaged`, verifying both package resources and the Windows archive include both TTFs, notice, CSS and `.streamlit/config.toml`, with no reads from `tmp/` or prototype export directories. The current archive deliberately filters `src` to `.py`/`.css` and omits `.streamlit`, so this regression must fail until fixed. Add `test_workspace_loads_without_external_assets`, recording network requests with only localhost allowed and checking font readiness and local component rendering; assert zero required external asset requests.
- [ ] **Step 2 — GREEN:** Extend archive allowlist with `.ttf` and the font notice path, and add `.streamlit/config.toml` plus the integration acceptance report to the package paths; keep exclusions for caches. Update package-data if resource verification exposes a gap. Document running with `scripts/start.ps1`, header project/protocol actions and form-switch behavior, replacing old sidebar instructions. Do not change backend behavior to get acceptance tests green.
- [ ] **Step 3:** Run `.venv/Scripts/python.exe -m pytest tests/unit tests/integration -q` and `.venv/Scripts/python.exe -m pytest tests/e2e -q` with isolated test stores/fake services. Expect all selected offline tests PASS. Do not run live/paid APIs to prove UI correctness.
- [ ] **Step 4:** Exercise protocol approval → synthetic import → V1 decision → V2/PDF → evidence → stage review → snapshot/draft ZIP through browser acceptance fixtures, and reopen persisted records. Retain current quality gates and verify official export is blocked when readiness is incomplete. Use real local fixture files and mock remote models/services explicitly; this does not establish real model quality.
- [ ] **Step 5:** Run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/package.ps1 -Version 0.1.0-prototype.1`, inspect `dist/slr-engine-0.1.0-prototype.1.zip` and test startup with packaged assets. Do not overwrite an existing archive; if that version already exists, increment the final number and record it. Record exact commands, counts, environment, 14 screenshot paths, visual differences, limitations and provenance in the acceptance report. Any unverified or divergent mandatory behavior must remain open rather than labeled done.
- [ ] **Step 6:** Self-check task/spec coverage, then obtain the whole-change review required by the chosen execution skill. Fix important findings with targeted regressions and rerun the affected checks. Commit documentation and packaging changes: `test: verify official prototype integration and distribution`. Do not merge/push/release without existing authorization for those actions.

## Self-review and execution handoff

Coverage checked: source/prototype references and architecture (Tasks 1–3), all 14 screens and current capabilities (Task 4), state/escaping/offline constraints (Tasks 1–3 and 5), complete acceptance and package assets (Task 5). All five Review Focus items have named tests above. Interfaces are defined where produced and consumed by later tasks. No product code, dependencies or migration have been changed during planning.

Plan awaits user review and execution-method selection required by `writing-plans`: **Native** runs tasks sequentially in this session with one independent whole-change review; **Subagent-driven** uses a fresh implementer and reviewer per task. Native is recommended here because header/context, shell and screen integration share the same app state and benefit from keeping that context together.
