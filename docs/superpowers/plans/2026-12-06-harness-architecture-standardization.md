# Harness & Skill Architecture Standardization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Chuẩn hóa kiến trúc AI harness của `slr-engine` theo chuẩn tự động khám phá của Antigravity (`AGENTS.md` + `.agents/{rules,skills}`), cô lập không phá hủy 683 skill/repo tham khảo ngoại vi sang `_external_harnesses/`, gỡ 2 gitlink mồ côi và khóa cấu trúc bằng kiểm thử tự động để hỗ trợ cải tiến công cụ nhanh, an toàn và ít nhiễu.

**Architecture:** Thiết kế theo mô hình Progressive Disclosure 3 tầng: (1) **Always-On Core** gồm `AGENTS.md` ở gốc (`<= 110` dòng) và `.agents/rules/git-and-workspace-safety.md` cung cấp lệnh chuẩn, bất biến kiến trúc `slr-engine` và hàng rào an toàn; (2) **On-Demand Project Skills** trong `.agents/skills/` gồm đúng 4 skill chuyên biệt phục vụ trực tiếp việc sửa lỗi, nâng cấp AI/RAG, kiểm định PRISMA/SWT302 và kiểm thử đóng gói `slr-engine` (kèm sensor `verify_harness.py`); (3) **Passive Reference Archive** chuyển nguyên trạng `skills/`, `specialists/`, `paper-qa/` và `.taste-skill/` vào `_external_harnesses/` (được loại khỏi Git và tìm kiếm mặc định qua `.gitignore` + `.ignore`).

**Tech Stack:** Antigravity Customization System (`AGENTS.md`, `.agents/rules/*.md`, `.agents/skills/*/SKILL.md`), Python 3.11 (`.venv\Scripts\python.exe`), `pytest`, PowerShell 5.1, Git.

**Spec:** [_research_intelligence/HARNESS_CAPABILITY_MAP.md](../../../_research_intelligence/HARNESS_CAPABILITY_MAP.md) và [_research_intelligence/QUALITY_AUDIT.md](../../../_research_intelligence/QUALITY_AUDIT.md) — người thực thi cần đọc cả hai tài liệu kiểm toán cùng kế hoạch này.

## Global Constraints

- **Cấm tự động Commit/Push (`no-auto-git-commit-push`)**: Tuyệt đối KHÔNG chạy `git commit` hoặc `git push` ở cuối mỗi task trừ khi người dùng ra lệnh tường minh; bước cuối mỗi task chỉ chạy kiểm tra `git status --short` và giữ thay đổi ở working tree để người dùng review.
- **Bảo toàn 100% mã nguồn sản phẩm & bằng chứng lịch sử**: Không sửa đổi bất kỳ file nào trong `src/`, `scripts/`, `references/`, `dist/`, `artifacts/test-runs/` hoặc `.venv/worktrees/slr-test-tooling`.
- **Dọn dẹp không phá hủy (Archive, Not Delete)**: Không xóa mất dữ liệu các kho chưa theo dõi; toàn bộ `skills/`, `specialists/`, `paper-qa/` và `.taste-skill/` phải được di chuyển nguyên vẹn vào `_external_harnesses/`. Không dùng `git reset --hard` hay `git clean`.
- **Không nhập khẩu hooks/plugins bên thứ ba hoặc bản sao trùng built-in**: `.agents/` tuyệt đối không chứa `hooks.json`, `.claude-plugin`, `.codex-plugin`, `.cursor-plugin`, script `.sh` không tương thích Windows, các skill trùng built-in của Antigravity (`agy-customizations`, `antigravity_guide`, `generative_ui`, `migrate-workflows`) hay skill lạc từ dự án khác (`harness-test` SocratesBridge, `iot-incident-resolution`, bộ BA SWP391).
- **Giới hạn ngân sách ngữ cảnh**: `AGENTS.md` gốc phải `<= 110` dòng và `< 8,000` bytes (dưới xa ngưỡng `24,000` bytes của Antigravity); mỗi `SKILL.md` trong `.agents/skills/` phải `<= 140` dòng, có YAML frontmatter `name` (viết thường gạch ngang, khớp tên thư mục) và `description` (`>= 40` ký tự, nêu rõ điều kiện kích hoạt).
- **Chuẩn chạy kiểm thử trên Windows**: Luôn gọi `.venv\Scripts\python.exe -m pytest -p no:cacheprovider --basetemp <tmp-guid>` để không đụng `.pytest_cache` đang khóa ACL và không chạm dữ liệu thật tại `%USERPROFILE%\SLR-Engine`.

## Review Focus

1. **YAML frontmatter lỗi cú pháp, thiếu `description` đủ rõ hoặc lọt shell hook vào `.agents/`**: Antigravity sẽ bỏ qua skill hoặc thực thi hook ngoài ý muốn — ghim bằng `test_workspace_skills_frontmatter_and_no_hooks` trong Task 1 & chạy lại ở Task 2, 4.
2. **Đường dẫn nội bộ trong `AGENTS.md` và `.agents/skills/*/SKILL.md` trỏ tới file không tồn tại sau khi dọn thư mục**: làm Agent đọc nhầm đường dẫn gãy — ghim bằng `test_harness_internal_paths_resolve` trong Task 1 & xác minh ở Task 2, 4.
3. **Sót gitlink `160000` trên Git index hoặc mất thư mục khi di chuyển sang `_external_harnesses/`**: làm `git submodule status` tiếp tục lỗi `128` hoặc mất tài liệu đối chiếu (`PaperQA2`, `STORM`, `slr-prisma`, `superpowers`) — ghim bằng `test_no_orphan_gitlinks_and_clean_root` trong Task 1 & xác minh ở Task 3, 4.
4. **Sửa `.gitignore` và thêm test mới làm lệch bảng băm `SHA-256` trong `_research_intelligence/`**: làm `check_staleness.py` trả về `exit 1` — ghim bằng `test_research_intelligence_staleness_clean` trong Task 1 & đồng bộ ở Task 4.
5. **Tệp cấu hình harness mới (`AGENTS.md`, `.agents/`, `.ignore`, `_external_harnesses/`) vô tình lọt vào gói phát hành `dist/slr-engine-*.zip`**: kiểm định lại bằng `tests/unit/ui/test_mac_distribution.py` ở Task 4.

## Bản đồ cấu trúc đích

```text
D:\project\slr-engine\
├── AGENTS.md                                              # [Create] Entry point luôn bật (<= 110 dòng)
├── .ignore                                                # [Create] Loại _external_harnesses/ khỏi ripgrep/code search
├── .gitignore                                             # [Modify] Bổ sung _external_harnesses/ và .superpowers/
├── .agents/
│   ├── rules/
│   │   └── git-and-workspace-safety.md                    # [Create] Quy tắc cấm auto commit/push & cô lập SLR_ENGINE_DATA
│   └── skills/
│       ├── slr-dev-verify/
│       │   ├── SKILL.md                                   # [Create] Runbook chạy test/E2E/package/migration trên Windows
│       │   └── scripts/
│       │       └── verify_harness.py                      # [Create] Sensor kiểm tra toàn vẹn harness & staleness
│       ├── slr-bugfix-and-refactor/
│       │   └── SKILL.md                                   # [Create] Quy trình sửa lỗi P0/P1 & bảo toàn tương thích schema v19
│       ├── slr-ai-evaluation/
│       │   └── SKILL.md                                   # [Create] Quy trình cải tiến V1/V2/RAG/Active Learning & EXP-07 holdout
│       └── slr-prisma-swt302/
│           └── SKILL.md                                   # [Create] Bất biến PRISMA 2020, cổng P1-P5 SWT302 & Classic Mac UI
├── _external_harnesses/                                   # [Create + Move] Kho tham khảo thụ động (git-ignored)
│   ├── README.md                                          # [Create] Danh mục tra cứu nhanh khi cần đối sánh ngoại vi
│   ├── skills-archive/                                    # [Move từ skills/] Bảo toàn nguyên vẹn 92 mục cũ
│   ├── specialists/                                       # [Move từ specialists/] Bảo toàn 11 repo nghiên cứu
│   ├── paper-qa/                                          # [Move từ paper-qa/] Bảo toàn PaperQA2
│   └── taste-skill-legacy/                                # [Move từ .taste-skill/] Bảo toàn direction.json lịch sử
└── tests/unit/core/
    └── test_harness_layout.py                             # [Create] Pytest gate bảo vệ kiến trúc harness lâu dài
```

---

### Task 1: Thiết lập Sensor `verify_harness.py`, Skill `slr-dev-verify` và Failing Test Gate

**Files:**
- Create: `.agents/skills/slr-dev-verify/scripts/verify_harness.py`
- Create: `.agents/skills/slr-dev-verify/SKILL.md`
- Create: `tests/unit/core/test_harness_layout.py`

**Interfaces:**
- Consumes: `subprocess`, `pathlib.Path`, `_research_intelligence/checkpoints/check_staleness.py`
- Produces:
  - `EXPECTED_SKILLS: tuple[str, ...] = ("slr-ai-evaluation", "slr-bugfix-and-refactor", "slr-dev-verify", "slr-prisma-swt302")`
  - `check_harness_layout(root: Path, *, scope: str = "all") -> list[str]` trong `.agents/skills/slr-dev-verify/scripts/verify_harness.py` (`scope` nhận `"all"` hoặc `"config"`; trả về danh sách lỗi rỗng `[]` khi hợp lệ; chạy trực tiếp CLI trả `exit 0` nếu rỗng, `exit 1` kèm JSON danh sách lỗi nếu có vi phạm).

- [x] **Step 1: Viết bộ unit test kiểm định kiến trúc harness trong `tests/unit/core/test_harness_layout.py`**

```python
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / ".agents" / "skills" / "slr-dev-verify" / "scripts" / "verify_harness.py"


def _load_verifier():
    assert SCRIPT.is_file(), f"Missing harness verifier script: {SCRIPT}"
    spec = importlib.util.spec_from_file_location("verify_harness", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_workspace_skills_frontmatter_and_no_hooks():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="config")
    assert not [e for e in errors if e.startswith("skill:")], errors


def test_harness_internal_paths_resolve():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="config")
    assert not [e for e in errors if e.startswith(("agents_md:", "path:"))], errors


def test_no_orphan_gitlinks_and_clean_root():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="all")
    assert not [e for e in errors if e.startswith(("git:", "root:"))], errors


def test_research_intelligence_staleness_clean():
    verifier = _load_verifier()
    errors = verifier.check_harness_layout(ROOT, scope="all")
    assert not [e for e in errors if e.startswith("staleness:")], errors
```

- [x] **Step 2: Chạy pytest để xác nhận test FAIL ban đầu (RED)**

Run:
```powershell
$bt = Join-Path (Resolve-Path "tmp").Path ("harness-t1-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_harness_layout.py -p no:cacheprovider --basetemp $bt -v
```
Expected: FAIL với `AssertionError: Missing harness verifier script`.

- [x] **Step 3: Cài đặt `.agents/skills/slr-dev-verify/scripts/verify_harness.py` và `.agents/skills/slr-dev-verify/SKILL.md`**

`check_harness_layout(root: Path, *, scope: str = "all") -> list[str]` kiểm tra tất định các tiền tố lỗi đúng như test ghim:
- `agents_md:`: `root / "AGENTS.md"` tồn tại, không rỗng, `<= 110` dòng, `< 8000` bytes; `.agents/rules/git-and-workspace-safety.md` tồn tại.
- `skill:`: tập thư mục con trong `root / ".agents" / "skills"` khớp chính xác `EXPECTED_SKILLS`; mỗi `SKILL.md` `<= 140` dòng, có YAML frontmatter `name == folder.name` và `len(description) >= 40`; trong `.agents/` không tồn tại bất kỳ file `hooks.json`, `plugin.json`, `*.sh` nào.
- `path:`: mọi backtick repo-relative path có dạng `(src|tests|docs|scripts|_research_intelligence|\.agents)/[A-Za-z0-9_./-]+` (bỏ hậu tố `#L...` và bỏ pattern chứa `*`) trong `AGENTS.md`, `.agents/rules/*.md`, và `.agents/skills/*/SKILL.md` đều tồn tại trên đĩa dưới `root`.
- Khi `scope == "all"`, kiểm tra thêm:
  - `git:`: `git -C <root> ls-files --stage` không có dòng nào bắt đầu bằng `160000 `; `git -C <root> submodule status` trả mã thoát `0`.
  - `root:`: ở gốc `root` không còn các thư mục chưa cô lập `skills`, `specialists`, `paper-qa`, `.taste-skill`; file `.ignore` và `.gitignore` đều chứa dòng `_external_harnesses/`.
  - `staleness:`: chạy `sys.executable _research_intelligence/checkpoints/check_staleness.py` trả mã thoát `0`.

Viết `.agents/skills/slr-dev-verify/SKILL.md` (`<= 120` dòng) đóng gói đầy đủ lệnh chạy unit test, core scale/recovery test, AI offline/live test, Playwright E2E (kèm biến môi trường `PLAYWRIGHT_BROWSERS_PATH`, `OMP_NUM_THREADS=1`, `-p no:cacheprovider`, `--basetemp`), `package.ps1` và `verify_harness.py`.

- [x] **Step 4: Chạy `verify_harness.py` trực tiếp để xác nhận sensor phát hiện đúng các lỗi hiện hữu trước khi cấu hình xong**

Run:
```powershell
.\.venv\Scripts\python.exe .agents/skills/slr-dev-verify/scripts/verify_harness.py
```
Expected: Exit code `1`, JSON đầu ra liệt kê rõ thiếu `AGENTS.md`, thiếu 3 skill còn lại, còn gitlink `160000` và còn `skills`/`specialists`/`paper-qa`/`.taste-skill` ở root.

- [x] **Step 5: Kiểm tra trạng thái working tree (không commit)**

Run: `git status --short`
Expected: Chỉ xuất hiện các file mới của Task 1 ở trạng thái untracked (`?? .agents/`, `?? tests/unit/core/test_harness_layout.py`); `git diff` trên file cũ trống.

---

### Task 2: Khởi tạo `AGENTS.md`, Safety Rule và 3 Skill Kỹ thuật Chuyên biệt của `slr-engine`

**Files:**
- Create: `AGENTS.md`
- Create: `.agents/rules/git-and-workspace-safety.md`
- Create: `.agents/skills/slr-bugfix-and-refactor/SKILL.md`
- Create: `.agents/skills/slr-ai-evaluation/SKILL.md`
- Create: `.agents/skills/slr-prisma-swt302/SKILL.md`

**Interfaces:**
- Consumes: `EXPECTED_SKILLS` và `check_harness_layout(ROOT, scope="config")` từ Task 1; tri thức đã xác minh trong `_research_intelligence/INDEX.md`, `_research_intelligence/QUALITY_AUDIT.md`, `docs/screen-spec.md`, `references/coursework/week7_full_content.md`.
- Produces: Toàn bộ tầng `scope="config"` vượt qua 100% kiểm định của `verify_harness.py`.

- [x] **Step 1: Viết `AGENTS.md` ở gốc dự án (`<= 110` dòng)**

Bao gồm đúng 5 mục ngắn gọn, thực chiến:
1. **Project Identity & Memory Router**: Định nghĩa 2 câu về `slr-engine` (`Python 3.11`, SQLite `WAL` schema `v19` 79 bảng, Streamlit Classic Mac `SCR-00`..`SCR-13`, Ollama cục bộ) và yêu cầu đọc `_research_intelligence/INDEX.md` trước khi khảo sát rộng thay vì đọc lại toàn bộ mã nguồn.
2. **Architecture & Layer Boundaries**: `src/slr_engine/core/` $\leftarrow$ `{workflows/, ai/}` $\leftarrow$ `ui/`; worker entrypoint `src/slr_engine/core/worker.py` (13 job kinds); UI entrypoint `src/slr_engine/ui/app.py`.
3. **Exact Windows Commands**: Lệnh chạy pytest chuẩn với `.venv\Scripts\python.exe`, `-p no:cacheprovider`, `--basetemp`; lệnh kiểm tra `.agents/skills/slr-dev-verify/scripts/verify_harness.py` và `_research_intelligence/checkpoints/check_staleness.py`.
4. **Non-Negotiable Domain & AI Invariants**: Tách biệt tuyệt đối bảng đề xuất `ai_*` và bảng chính thức (`screening_decisions`, `evidence_values`, `claims`); kiểm tra substring trích dẫn nguyên văn (`src/slr_engine/workflows/extraction/evidence.py`); khóa bất biến `SHA-256` trên `protocol_versions`, `snapshots`, `ai_evaluation_sets`; bảo toàn tương thích ngược với `tests/fixtures/slr/compatibility/ai17-workspace.zip`; UI offline 100%.
5. **Do-Not-Touch & Git Guardrails**: Không tự chạy `git commit`/`git push`; không sửa `dist/`, `artifacts/test-runs/20261205/`, `.pytest_cache` hay `.venv/worktrees/`; kho tham khảo ngoại vi nằm tại `_external_harnesses/` (chỉ đọc khi người dùng yêu cầu đối sánh).

- [x] **Step 2: Viết `.agents/rules/git-and-workspace-safety.md`**

Chuyển hóa và tinh gọn quy tắc từ `skills/rules/no-auto-git-commit-push.md` kết hợp quy tắc cô lập dữ liệu: cấm tự động `git commit`, `git push`, `git reset --hard`, `git clean`, `git add .`; bắt buộc mọi thử nghiệm runtime/UI/worker phải trỏ `SLR_ENGINE_DATA` vào thư mục tạm trong `tmp/`.

- [x] **Step 3: Viết 3 skill chuyên biệt phục vụ cải tiến `slr-engine` (`<= 140` dòng/skill)**

1. `.agents/skills/slr-bugfix-and-refactor/SKILL.md` (`name: slr-bugfix-and-refactor`): Quy trình sửa các lỗi trong `_research_intelligence/QUALITY_AUDIT.md` (như `src/slr_engine/workflows/screening/v2.py`, `src/slr_engine/workflows/review/stages.py` vs `src/slr_engine/workflows/reporting/quality.py`, `src/slr_engine/ai/retrieval.py`, `src/slr_engine/workflows/search/boolean_ast.py`) — tra cứu `SYMBOL_INDEX.jsonl` + `DEPENDENCY_GRAPH.json`, viết regression test với `tests/support/fake_services.py`, kiểm tra tương thích `tests/integration/core/test_repository_compatibility.py`, và cập nhật `_research_intelligence` sau khi sửa.
2. `.agents/skills/slr-ai-evaluation/SKILL.md` (`name: slr-ai-evaluation`): Quy trình nâng cấp Active Learning (`src/slr_engine/ai/active_learning.py`), Hybrid RRF Retrieval (`src/slr_engine/ai/retrieval.py`), Reranking (`src/slr_engine/ai/reranking.py`), Evidence Graph (`src/slr_engine/ai/evidence_graph.py`), GraphRAG (`src/slr_engine/ai/rag.py`) và chạy đánh giá chuẩn khóa trước `src/slr_engine/ai/evaluation/evaluation_sets.py` + `src/slr_engine/ai/evaluation/ai_evaluation.py` (lưu ý truyền `think=False` cho JSON prompts với `qwen3.5:4b`, dùng biến môi trường `SLR_OLLAMA_BASE_URL` mặc định `http://127.0.0.1:11434`, và phân biệt kiểm tra cú pháp substring với kiểm chứng ngữ nghĩa `claim_support`).
3. `.agents/skills/slr-prisma-swt302/SKILL.md` (`name: slr-prisma-swt302`): Tổng hợp quy tắc nghiệp vụ PRISMA 2020 và SWT302 Week 7 (`references/coursework/week7_full_content.md`) cùng hợp đồng giao diện Classic Mac (`docs/screen-spec.md`, `src/slr_engine/ui/mac/screens.py`): công thức cổng `P1`–`P5`, rubric 4 tiêu chí `Tin cậy` (`src/slr_engine/workflows/synthesis/rubric.py`), kiểm chéo mù 20% V1 ($\kappa$) và $\ge 20\%$ chứng cứ (`>10%` kích hoạt `full_recheck_required`), điều kiện `GAP-T/M/D/C` ($\ge 3$ nhóm tác giả đầu, kiểm tra bài giải quyết có `Tin cậy >= Vừa` và cảnh báo `"nền yếu"`), cùng quy tắc chống XSS/tài nguyên mạng ngoài trên UI.

- [x] **Step 4: Chạy pytest cho phần kiểm định cấu hình (`scope="config"`)**

Run:
```powershell
$bt = Join-Path (Resolve-Path "tmp").Path ("harness-t2-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_harness_layout.py -k "frontmatter or paths_resolve" -p no:cacheprovider --basetemp $bt -v
```
Expected: `2 passed`.

- [x] **Step 5: Kiểm tra trạng thái working tree (không commit)**

Run: `git status --short`
Expected: Xuất hiện `AGENTS.md`, `.agents/`, `tests/unit/core/test_harness_layout.py`; không có file `src/` nào bị sửa đổi.

---

### Task 3: Cô lập Kho Ngoại vi sang `_external_harnesses/`, Sửa Gitlinks Mồ côi & Cấu hình `.gitignore` / `.ignore`

**Files:**
- Create: `_external_harnesses/README.md`
- Create: `.ignore`
- Modify: `.gitignore:1-16`
- Move (non-destructive):
  - `skills/` $\rightarrow$ `_external_harnesses/skills-archive/`
  - `specialists/` $\rightarrow$ `_external_harnesses/specialists/`
  - `paper-qa/` $\rightarrow$ `_external_harnesses/paper-qa/`
  - `.taste-skill/` $\rightarrow$ `_external_harnesses/taste-skill-legacy/`

**Interfaces:**
- Consumes: Git index hiện tại (chứa 2 mục `160000`: `skills/open-sdlc-skills`, `skills/superpowers`).
- Produces: Root repo sạch nhiễu, `git submodule status` trả `0`, `test_no_orphan_gitlinks_and_clean_root` PASS.

- [x] **Step 1: Gỡ 2 gitlink `160000` mồ côi khỏi Git index (giữ nguyên toàn bộ file trên đĩa)**

Run:
```powershell
git rm --cached skills/open-sdlc-skills skills/superpowers
git ls-files --stage | Select-String "^160000 "
```
Expected: `git rm --cached` thành công; lệnh `Select-String "^160000 "` trả về rỗng; cả hai thư mục trên đĩa vẫn còn nguyên.

- [x] **Step 2: Di chuyển không phá hủy 4 thư mục ngoại vi vào `_external_harnesses/` và tạo `_external_harnesses/README.md`**

Run:
```powershell
New-Item -ItemType Directory -Path "_external_harnesses" -Force | Out-Null
Move-Item -LiteralPath "skills" -Destination "_external_harnesses/skills-archive"
Move-Item -LiteralPath "specialists" -Destination "_external_harnesses/specialists"
Move-Item -LiteralPath "paper-qa" -Destination "_external_harnesses/paper-qa"
Move-Item -LiteralPath ".taste-skill" -Destination "_external_harnesses/taste-skill-legacy"
```
Viết `_external_harnesses/README.md` (`<= 60` dòng) ghi mục lục các kho lưu trữ tại đây (`PaperQA2`, `STORM`, `slr-prisma`, `Research-Agent-Harness`, `ARIS`, `research-agent-skills`, `claude-scientific-writer`, `superpowers`, `skills-archive`) để tra cứu thủ công khi cần đối sánh học thuật hoặc viết bài báo mà không làm nhiễu môi trường phát triển `slr-engine`.

- [x] **Step 3: Cập nhật `.gitignore` và tạo `.ignore`**

Trong `.gitignore`, giữ nguyên các dòng hiện có và bổ sung:
```gitignore
_external_harnesses/
.superpowers/
```
Tạo `.ignore` ở gốc dự án để `rg` (ripgrep) và công cụ tìm kiếm mã nguồn bỏ qua kho lưu trữ ngoại vi và file chỉ mục JSONL lớn theo mặc định:
```gitignore
_external_harnesses/
_research_intelligence/*.jsonl
```

- [x] **Step 4: Chạy test kiểm định Git index và cấu trúc root**

Run:
```powershell
$bt = Join-Path (Resolve-Path "tmp").Path ("harness-t3-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_harness_layout.py -k "not staleness" -p no:cacheprovider --basetemp $bt -v
git submodule status
```
Expected: `3 passed`, `git submodule status` thoát với mã `0` (không còn lỗi `no submodule mapping found in .gitmodules`).

- [x] **Step 5: Kiểm tra bảo toàn dữ liệu trong `_external_harnesses/` và `git status --short`**

Run:
```powershell
Test-Path "_external_harnesses/skills-archive/superpowers/SKILL.md", "_external_harnesses/specialists/slr-prisma/SKILL.md", "_external_harnesses/paper-qa/README.md", "_external_harnesses/taste-skill-legacy/direction.json"
git status --short
```
Expected: Xác nhận các đường dẫn lưu trữ tồn tại (`skills-archive/superpowers/AGENTS.md`, `slr-prisma/SKILL.md`, `paper-qa/README.md`, `direction.json`); `_external_harnesses/` không làm bẩn `git status`.

---

### Task 4: Đồng bộ `_research_intelligence/` và Chạy Cổng Hồi quy Toàn diện

**Files:**
- Modify: `_research_intelligence/HARNESS_CAPABILITY_MAP.md`
- Modify: `_research_intelligence/FILE_MANIFEST.jsonl`
- Modify: `_research_intelligence/FILE_KNOWLEDGE_INDEX.jsonl`
- Modify: `_research_intelligence/READING_STATE.json`

**Interfaces:**
- Consumes: Toàn bộ file đã tạo/sửa ở Task 1–3; `_research_intelligence/checkpoints/check_staleness.py`.
- Produces: `test_harness_layout.py` (`4/4 passed`), `check_staleness.py` (`exit 0`), `tests/unit/` (bao gồm `test_mac_distribution.py`) xanh toàn bộ.

- [x] **Step 1: Cập nhật `_research_intelligence/HARNESS_CAPABILITY_MAP.md` và đồng bộ mã băm `SHA-256` trong các chỉ mục JSONL**

1. Cập nhật `_research_intelligence/HARNESS_CAPABILITY_MAP.md` phản ánh kiến trúc 3 tầng mới (`AGENTS.md`, `.agents/rules/`, 4 skill `.agents/skills/slr-*`, sensor `verify_harness.py`, và kho lưu trữ `_external_harnesses/`).
2. Chạy một đoạn script Python tất định cập nhật lại `sha256` của `.gitignore`, loại bỏ mục cũ `.taste-skill/direction.json` (đã chuyển vào kho excluded `_external_harnesses/taste-skill-legacy/`), và bổ sung các tệp in-scope mới (`AGENTS.md`, `.ignore`, `.agents/rules/git-and-workspace-safety.md`, 4 file `.agents/skills/*/SKILL.md`, `.agents/skills/slr-dev-verify/scripts/verify_harness.py`, `tests/unit/core/test_harness_layout.py`) vào `FILE_MANIFEST.jsonl`, `FILE_KNOWLEDGE_INDEX.jsonl` và `READING_STATE.json`.

- [x] **Step 2: Chạy `check_staleness.py` và `verify_harness.py` toàn phần**

Run:
```powershell
.\.venv\Scripts\python.exe _research_intelligence/checkpoints/check_staleness.py
.\.venv\Scripts\python.exe .agents/skills/slr-dev-verify/scripts/verify_harness.py
```
Expected: Cả hai lệnh đều thoát với mã `0`; `check_staleness.py` báo `"stale": [], "missing": []`.

- [x] **Step 3: Chạy toàn bộ `tests/unit/` (bao gồm `test_harness_layout.py` và `test_mac_distribution.py`)**

Run:
```powershell
$bt = Join-Path (Resolve-Path "tmp").Path ("harness-t4-" + [guid]::NewGuid().ToString("N"))
$env:PYTHONPATH = (Resolve-Path "src").Path
.\.venv\Scripts\python.exe -m pytest tests/unit -p no:cacheprovider --basetemp $bt -v
```
Expected: Toàn bộ unit tests PASS (`100%`), xác nhận gói phát hành `.zip` từ `scripts/package.ps1` vẫn hoạt động bình thường và không bị lẫn tệp harness.

- [x] **Step 4: Kiểm tra trạng thái cuối cùng tại working tree (tuân thủ `no-auto-git-commit-push`)**

Run:
```powershell
git status --short
git diff --stat
```
Expected: Chỉ hiển thị xóa index 2 gitlink cũ (`D  skills/open-sdlc-skills`, `D  skills/superpowers`), sửa `.gitignore`, và các tệp mới (`AGENTS.md`, `.ignore`, `.agents/`, `tests/unit/core/test_harness_layout.py`, `docs/superpowers/plans/2026-12-06-harness-architecture-standardization.md`, `_research_intelligence/`); tuyệt đối không có thay đổi nào trong `src/` hay `scripts/`. Dừng lại và báo cáo kết quả để người dùng review trước khi quyết định `git commit`.
