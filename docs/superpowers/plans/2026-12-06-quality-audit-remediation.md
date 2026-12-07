# Quality Audit Remediation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `.agents/skills/slr-bugfix-and-refactor/SKILL.md`, `.agents/skills/slr-ai-evaluation/SKILL.md`, `.agents/skills/slr-prisma-swt302/SKILL.md`, and `.agents/skills/slr-dev-verify/SKILL.md` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Khắc phục tuần tự toàn bộ 18 vấn đề chất lượng đã thẩm định trên `slr-engine` (Must fix `#1–#7` $\rightarrow$ Should fix `#8–#15` $\rightarrow$ Nice to have `#16–#18`) bằng các bản vá tối giản, có regression test đi kèm, bảo toàn 100% tương thích ngược với dữ liệu schema `v19` (`ai17-workspace.zip`) và hợp đồng đóng gói Windows.

**Architecture:** Giữ nguyên kiến trúc 4 tầng (`core/` $\leftarrow$ `{workflows/, ai/}` $\leftarrow$ `ui/`), schema SQLite `PRAGMA user_version = 19` (không thêm/xóa bảng để bảo toàn `sqlite_master` của `ai17-workspace.zip`) và chữ ký các job handler hiện có. Sửa trực tiếp tại gốc phát sinh lỗi theo 5 cụm nghiệp vụ độc lập, sau đó khóa sổ bằng cổng kiểm thử hồi quy toàn diện và đồng bộ lại chỉ mục `_research_intelligence/`.

**Tech Stack:** Python `3.11` (`.venv\Scripts\python.exe`), SQLite `WAL` + `FTS5`, `httpx`, `scikit-learn`, `PyMuPDF`, `Streamlit`, `pytest`, PowerShell 5.1.

**Spec:** [_research_intelligence/QUALITY_AUDIT.md](../../../_research_intelligence/QUALITY_AUDIT.md), [AGENTS.md](../../../AGENTS.md), và 4 runbook trong `.agents/skills/slr-*/SKILL.md`.

## Global Constraints

- **Tuân thủ `.agents/rules/git-and-workspace-safety.md`**: Tuyệt đối KHÔNG tự động chạy `git commit` hay `git push` sau mỗi task; chỉ kiểm tra `git status --short` và giữ thay đổi ở working tree để người dùng review.
- **Bảo toàn Schema `v19` & Tương thích ngược**: Không thay đổi danh sách/câu lệnh `CREATE TABLE` trong `src/slr_engine/core/schema.py` hoặc bảng ảo `ai_passage_fts` để `tests/integration/core/test_repository_compatibility.py` khớp tuyệt đối `expected['schema']`.
- **Bảo toàn Monkeypatch trong Test Suite**: Giữ nguyên cách gọi `httpx.post(ollama_base() + "/api/generate", ...)` tại từng module AI (`rag.py`, `evidence_graph.py`, v.v.) khi bổ sung `"think": False` để không làm gãy các test đang `monkeypatch.setattr(module.httpx, "post", ...)`.
- **Không đổi `PROMPT_HASH` hoặc cấu trúc Snapshot**: Không sửa nội dung chuỗi hằng `PROMPT` hiện có; không thay đổi định dạng khóa JSON chuẩn hóa của `protocol_versions`, `snapshots`, `ai_evaluation_sets`.
- **Chuẩn chạy pytest trên Windows**: Luôn truyền `-p no:cacheprovider --basetemp <tmp-guid>` bằng `.\.venv\Scripts\python.exe` và đặt `$env:PYTHONPATH = (Resolve-Path "src").Path`.
- **Không chạm vùng đóng băng**: Không sửa `dist/`, `artifacts/test-runs/20261205/`, `references/coursework/`, `.pytest_cache` hay `.venv/worktrees/`.

## Review Focus

1. **Đoạn V2 bị lỗi JSON (`invalid_output=True`) vô tình được coi là `"NO"` cho tiêu chí loại trừ**: Nếu LLM trả JSON hỏng trên trang Phương pháp, không được phép kết luận bài báo thỏa tiêu chí loại trừ — chỉ bỏ qua `"UNKNOWN"` khi `not any(f.get("invalid_output") for f in findings)` và có ít nhất 1 đoạn hợp lệ xác nhận `"NO"`, ghim bằng test trong Task 1.
2. **Độ phân giải đồng hồ Windows làm `record_review` trùng đúng microsecond với dữ liệu vừa ghi**: Khi đổi `quality.py:readiness` sang `>=` giống `stages.py`, nếu `record_review` rơi cùng tick đồng hồ với `decide`/`save_evidence` ngay trước đó, review vừa tạo sẽ bị báo cũ ngay lập tức — chống bằng bước tịnh tiến `+1 microsecond` trong `record_review` khi `now <= latest_input`, ghim ở Task 4.
3. **Tái sử dụng file PDF gốc trong `transcribe_page` làm gãy `backup.py:restore`**: `restore()` hiện kiểm tra cứng file `projects/<pid>/documents/<doc_id>.pdf` cho mọi dòng trong `documents` — khi `transcribe_page` trỏ chung về file PDF gốc `<source_doc_id>.pdf`, `restore()` phải tra bảng `document_transcriptions` để ánh xạ về file gốc hiện hữu, ghim bằng test backup/restore sau nhập tay ở Task 5.
4. **Lọc cặp `evidence_graph` theo top-$k$ vô tình loại mất cặp khác bài khi vector nhúng hằng số trong test giả lập**: Khi các vector bằng nhau (như `[[1.0]]` trong `test_ai_graph.py`), hàm chọn cặp vẫn phải giữ ổn định các cặp *khác `paper_id`* trong top-$k$ (`max_neighbors=8`), chỉ loại bỏ cặp cùng `paper_id`, ghim ở Task 3.
5. **Truy vấn trực tiếp `ai_passage_fts` trả thiếu kết quả khi từ khóa chứa ký tự đặc biệt hoặc DB chưa từng gọi `index_document`**: Chuẩn hóa biểu thức `MATCH` an toàn và fallback êm về `:memory:` FTS5 nếu bảng `ai_passage_fts` chưa tồn tại trong `sqlite_master`, ghim ở Task 4.

## Thứ tự ánh xạ 18 mục thẩm định vào 6 Task

| Task | Các mục thẩm định được giải quyết | Nhóm ưu tiên |
|---|---|---|
| **Task 1** | `#1` (V2 multi-page `INCLUDE` & overlap), `#4` (`propose_v1` `user@host` SSRF) | **Must fix** |
| **Task 2** | `#2` (Semantic Scholar retry & `429`), `#3` (UI resume `snowball_page`), `#5` (`restore` leak & cleanup) | **Must fix** |
| **Task 3** | `#6` (17k UI/Active Learning cache & job limit), `#7` ($O(N^2)$ `evidence_graph`), `#10` (`balanced` LR & `extraction_accuracy`) | **Must fix + Should fix** |
| **Task 4** | `#8` (`>=` vs `>` freshness), `#9` (`think=False`), `#11` (persistent `ai_passage_fts`), `#14` (SWT302 `GAP` rules) | **Should fix** |
| **Task 5** | `#12` (`processes.py` `tmp/`), `#13` (port `11434`), `#15` (tách `render_stage`), `#16` (gỡ `pdfplumber`), `#17` (`transcribe_page` PDF dedup), `#18` (`boolean_ast` `RPAREN`) | **Should fix + Nice to have** |
| **Task 6** | Kiểm định hồi quy toàn bộ (`unit` + `integration` + `e2e` shell + `package.ps1`) & đồng bộ `_research_intelligence/` | **Verification Gate** |

---

### Task 1: Sửa Sàng lọc Toàn văn V2 Đa trang, Chồng lấp Đoạn & Khóa SSRF `propose_v1` (`#1`, `#4`)

**Files:**
- Modify: `src/slr_engine/workflows/screening/v2.py:20-45, 72-78, 125-159`
- Modify: `src/slr_engine/workflows/screening/screening.py:13-42`
- Test: `tests/integration/ai/test_ai_roles.py`, `tests/integration/test_acceptance_core.py`

**Interfaces:**
- Consumes: `CHUNK_SIZE` (`3500`) từ `slr_engine.workflows.extraction.extraction`, `urllib.parse.urlsplit`.
- Produces:
  - `V2_CHUNK_OVERLAP: int = 250` và `_chunk_offsets(length: int, size: int = CHUNK_SIZE, overlap: int = V2_CHUNK_OVERLAP) -> list[int]` trong `v2.py` (với trang `0 < len(text) <= size` trả về đúng `[0]`; với trang dài hơn trượt bước `size - overlap` và dừng ngay khi cửa sổ trước đã chạm cuối trang).
  - Giữ nguyên chữ ký `start_v2`, `process_v2_page`, `v2_summary`, `propose_v1`.

- [x] **Step 1: Viết failing tests cho V2 đa trang + overlap và chặn `user@host` trong `propose_v1`**

Thêm vào `tests/integration/ai/test_ai_roles.py`:
```python
def test_v2_multipage_allows_unknown_exclusions_on_unrelated_pages_and_overlaps_long_pages(study, fake_services):
    import pymupdf
    from slr_engine.workflows.screening.v2 import start_v2, process_v2_page, v2_summary, _chunk_offsets
    db, project, revision, _ = study
    import_csv(study)
    paper = next(p["id"] for p in list_papers(db, project, revision) if p["title"] == "Heritage VQA benchmark")
    decide(db, project, revision, paper, "V1", "INCLUDE", "Eligible", "Heritage VQA benchmark", "researcher")
    doc_pdf = pymupdf.open()
    p1 = doc_pdf.new_page()
    p1.insert_text((72, 72), "Published in 2023. Evaluates heritage visual question answering benchmark.")
    p2 = doc_pdf.new_page()
    p2.insert_text((72, 72), "References: [1] Smith 2019.")
    attach_pdf(db, project, paper, doc_pdf.tobytes())
    assert _chunk_offsets(4000, 3500, 250) == [0, 3250]
    assert _chunk_offsets(3500, 3500, 250) == [0]
    enqueue_identity(fake_services)
    fake_services.enqueue(
        "POST", "/api/generate",
        {"json": {"response": json.dumps({
            "branches": [{"id": "B1", "answer": "YES", "quote": "heritage visual question answering benchmark"},
                         {"id": "B2", "answer": "UNKNOWN", "quote": ""}],
            "exclusions": [{"id": "E1", "answer": "NO", "quote": "Published in 2023"}],
        })}},
        {"json": {"response": json.dumps({
            "branches": [{"id": "B1", "answer": "UNKNOWN", "quote": ""},
                         {"id": "B2", "answer": "UNKNOWN", "quote": ""}],
            "exclusions": [{"id": "E1", "answer": "UNKNOWN", "quote": ""}],
        })}},
    )
    run = start_v2(db, project, revision, paper, "model")
    for _ in range(2):
        assert run_next(db, {"v2_page": process_v2_page})
    summary = v2_summary(db, run)
    assert summary["label"] == "INCLUDE"
    assert summary["page"] == 1
```
Thêm vào `tests/integration/test_acceptance_core.py`:
```python
def test_propose_v1_rejects_credential_host_confusion():
    with pytest.raises(ValueError):
        propose_v1("Title", "Abstract text", {}, "model", base_url="http://127.0.0.1:11434@evil.example")
```

- [x] **Step 2: Chạy pytest để xác nhận 2 test mới FAIL**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t1-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/integration/ai/test_ai_roles.py -k "v2_multipage" tests/integration/test_acceptance_core.py -k "credential_host_confusion" -p no:cacheprovider --basetemp $bt -v
```
Expected: Cả 2 test đều FAIL (`summary["label"] == "Unsure"` và `propose_v1` cố gọi mạng thay vì ném `ValueError`).

- [x] **Step 3: Cài đặt bản vá trong `v2.py` và `screening.py`**

1. Trong `src/slr_engine/workflows/screening/v2.py`:
   - Cài đặt `_chunk_offsets(length: int, size: int = CHUNK_SIZE, overlap: int = 250) -> list[int]` dùng trong `start_v2`.
   - Trong `v2_summary`: thêm kiểm tra `has_invalid = any(f.get("invalid_output", False) for f in findings)`. Với nhóm `"exclusions"`, nếu `positive` (`answer == "YES"`) thì gán `positive`; ngược lại nếu `not has_invalid` và có ít nhất một mục `item.get("answer") == "NO"` (`first_no`), gán `first_no` (các đoạn `"UNKNOWN"` trên trang phụ không chặn kết luận `"NO"`). Với nhóm `"branches"` giữ nguyên ưu tiên `YES` $\rightarrow$ tất cả `NO` $\rightarrow$ `UNKNOWN`. Thêm `"think": False` vào JSON `/api/generate` ở dòng `73`.
2. Trong `src/slr_engine/workflows/screening/screening.py`:
   - Dùng `urllib.parse.urlsplit(base_url)`: ném `ValueError` nếu `parsed.scheme != "http"`, `parsed.hostname not in ("127.0.0.1", "localhost")`, `not parsed.port`, hoặc có bất kỳ `parsed.username`, `parsed.password`, `parsed.query`, `parsed.fragment`, hay `parsed.path not in ("", "/")`.
   - Xóa dòng `import json` lặp ở dòng `37` và thêm `"think": False` vào payload `/api/generate`.

- [x] **Step 4: Chạy lại test để xác nhận PASS**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t1-pass-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/integration/ai/test_ai_roles.py tests/integration/test_acceptance_core.py -p no:cacheprovider --basetemp $bt -v
```
Expected: PASS `100%`.

---

### Task 2: Khôi phục Tự thử lại Semantic Scholar, Nút Chạy lại Snowballing & Đóng An toàn `backup.py:restore` (`#2`, `#3`, `#5`)

**Files:**
- Modify: `src/slr_engine/workflows/search/source_adapters.py:65-68, 118-137`
- Modify: `src/slr_engine/core/worker.py:70-84`
- Modify: `src/slr_engine/ui/app.py:660-666`
- Modify: `src/slr_engine/core/backup.py:51-93`
- Create: `tests/unit/core/test_worker_and_backup_fixes.py`

**Interfaces:**
- Consumes: `RetryLater`, `enqueue` từ `slr_engine.core.jobs`; `set_citation_paused` từ `slr_engine.workflows.search.snowball`.
- Produces:
  - `process_semantic_scholar_page` tiếp tục chạy khi `status in ("pending", "incomplete")`, và tự gọi `enqueue(db, "semantic_scholar_page", {"batch_id": batch_id, "cursor": next_cursor})` khi còn `next_cursor` và batch đang `"pending"`.
  - `worker.py:run_next`: khi bắt `RetryLater`, cho phép tối đa `8` lần hoãn (`attempts < 8`) trước khi đánh dấu `'failed'` (giữ ngưỡng `attempts < 2` cho lỗi cứng thông thường).
  - `backup.py:restore`: đóng kết nối SQLite bằng `closing(...)` và xóa sạch thư mục đích vừa tạo nếu giải nén/kiểm tra ném ngoại lệ.

- [x] **Step 1: Viết bộ unit/integration test cho cả 3 lỗi trong `tests/unit/core/test_worker_and_backup_fixes.py`**

```python
from __future__ import annotations
import io, zipfile
from pathlib import Path
import httpx
import pytest
from slr_engine.core.backup import backup, restore
from slr_engine.core.jobs import enqueue
from slr_engine.core.store import create_project, open_store
from slr_engine.core.worker import run_next
from slr_engine.workflows.protocol import approve_protocol, save_draft
from slr_engine.workflows.search.source_adapters import process_semantic_scholar_page, start_source_search


def test_semantic_scholar_retries_after_timeout_and_survives_three_429s(tmp_path, monkeypatch):
    monkeypatch.setenv("SLR_OFFLINE_TEST", "1")
    monkeypatch.setenv("SLR_SEMANTIC_SCHOLAR_BASE_URL", "http://127.0.0.1:19999")
    with open_store(tmp_path / "data") as db:
        pid = create_project(db, "S2 Retry")
        rev = save_draft(db, pid, {"profile": "Tùy chỉnh", "rq": "RQ?", "sources": ["Semantic Scholar"],
                                   "search_string": "vqa", "inclusion": ["in"], "exclusion": ["ex"],
                                   "branches": [{"id": "B1", "description": "in"}]})
        approve_protocol(db, rev, "reviewer")
        batch_id = start_source_search(db, pid, rev, "Semantic Scholar", "vqa")
        calls = {"n": 0}

        def fake_get(url, **kwargs):
            calls["n"] += 1
            req = httpx.Request("GET", url)
            if calls["n"] == 1:
                raise httpx.ReadTimeout("timeout", request=req)
            if calls["n"] in (2, 3, 4):
                return httpx.Response(429, headers={"Retry-After": "1"}, request=req)
            return httpx.Response(200, json={"total": 1, "data": [{"paperId": "P1", "title": "Paper 1", "year": 2023}]}, request=req)

        monkeypatch.setattr("slr_engine.workflows.search.source_adapters.httpx.get", fake_get)
        for _ in range(5):
            db.connection.execute("UPDATE jobs SET available_at=NULL")
            assert run_next(db, {"semantic_scholar_page": process_semantic_scholar_page})
        status, received = db.connection.execute("SELECT status, received FROM search_batches WHERE id=?", (batch_id,)).fetchone()
        assert (status, received) == ("complete", 1)


def test_failed_restore_cleans_destination_and_closes_sqlite_handle(tmp_path):
    src = tmp_path / "src_store"
    with open_store(src) as db:
        pid = create_project(db, "Backup Test")
        db.connection.execute("INSERT INTO papers (id,project_id,title) VALUES ('00000000-0000-0000-0000-000000000001',?,?)", (pid, "T"))
        db.connection.execute("INSERT INTO documents VALUES ('00000000-0000-0000-0000-000000000002','00000000-0000-0000-0000-000000000001','abc','missing.pdf','parsed','[]','2026-01-01T00:00:00Z')")
    bad_zip = tmp_path / "broken.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.write(src / "slr.sqlite3", "slr.sqlite3")
    dest = tmp_path / "restored"
    with pytest.raises(ValueError, match="thiếu PDF"):
        restore(bad_zip, dest)
    assert not dest.exists() or not any(dest.iterdir())
```

- [x] **Step 2: Chạy pytest để xác nhận test mới FAIL**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t2-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_worker_and_backup_fixes.py -p no:cacheprovider --basetemp $bt -v
```
Expected: FAIL trên cả 2 test (`status == 'incomplete'` và `dest` còn chứa `slr.sqlite3` bị khóa).

- [x] **Step 3: Cài đặt bản vá trong `source_adapters.py`, `worker.py`, `app.py` và `backup.py`**

1. `source_adapters.py`: Đổi dòng `66` thành `if status in ("paused", "complete") or cursor != expected_cursor:` (giống `discovery.py:439`); sau khối `with db.connection:` ở dòng `124`, đọc lại `current_status` và nếu `next_cursor and current_status == "pending"` thì gọi `enqueue(db, "semantic_scholar_page", {"batch_id": batch_id, "cursor": next_cursor})`.
2. `worker.py`: Trong khối `except Exception as exc:` (`L70-84`), đặt `max_retries = 8 if isinstance(exc, RetryLater) else 2` và dùng `"pending" if attempts < max_retries else "failed"` (cùng `attempts >= max_retries` cho dòng `76`).
3. `ui/app.py`: Import `set_citation_paused` từ `slr_engine.workflows.search.snowball` và thêm `elif job["kind"] == "snowball_page": set_citation_paused(db, job["payload"]["batch_id"], False)` ngay dưới dòng `662`.
4. `backup.py`: Bọc toàn bộ thân hàm `restore` sau khi tạo/kiểm tra `destination` trong `try ... except Exception:` để xóa sạch nội dung vừa giải nén (`shutil.rmtree(destination, ignore_errors=True)`) khi lỗi, và đổi `with sqlite3.connect(destination / "slr.sqlite3") as connection:` thành `with closing(sqlite3.connect(destination / "slr.sqlite3")) as connection:` kèm `with connection:` cho các câu `UPDATE`.

- [x] **Step 4: Chạy lại test để xác nhận PASS**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t2-pass-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_worker_and_backup_fixes.py tests/integration/core/test_recovery.py -p no:cacheprovider --basetemp $bt -v
```
Expected: PASS `100%`.

---

### Task 3: Tối ưu Tải 17.000 Bài, Active Learning Cân bằng Lớp, Lọc Top-$k$ Đồ thị & Chuẩn hóa `extraction_accuracy` (`#6`, `#7`, `#10`)

**Files:**
- Modify: `src/slr_engine/ai/active_learning.py:10-90`
- Modify: `src/slr_engine/core/jobs.py:92-114`
- Modify: `src/slr_engine/ui/app.py:641-667`
- Modify: `src/slr_engine/ai/evidence_graph.py:83-168`
- Modify: `src/slr_engine/ai/evaluation/ai_evaluation.py:62-70, 198-217`
- Test: `tests/integration/ai/test_ai_active_learning.py`, `tests/integration/ai/test_ai_graph.py`

**Interfaces:**
- Consumes: `ai_queue_orders`, `paper_aliases`, `ai_embedding_versions` trong SQLite.
- Produces:
  - `list_project_jobs(db, project_id: str, *, limit: int | None = None) -> list[dict]` trong `core/jobs.py` (mặc định `limit=None` giữ nguyên tương thích cho mọi caller cũ; `ui/app.py` truyền `limit=300` kèm caption tổng số job).
  - `_candidate_pairs(db, project_id: str, passages: list[tuple], *, max_neighbors: int = 8) -> list[tuple[tuple, tuple]]` trong `evidence_graph.py` (loại bỏ cặp cùng `paper_id`, xếp hạng theo độ tương đồng cosine từ `ai_embedding_versions` hoặc Jaccard từ vựng khi thiếu vector, giữ tối đa `max_neighbors` láng giềng cho mỗi đoạn).

- [x] **Step 1: Viết failing tests cho cache Active Learning, lọc cặp cùng paper / top-$k$ của `evidence_graph` và so khớp không phân biệt hoa-thường**

1. Thêm vào `tests/integration/ai/test_ai_active_learning.py`: kiểm tra gọi `prioritize_v1(db, run)` lần 2 liên tiếp khi không có quyết định mới **không** gọi lại `LogisticRegression.fit` (dùng `monkeypatch` đếm số lần `fit == 1`).
2. Thêm vào `tests/integration/ai/test_ai_graph.py`: lưu 2 ô bằng chứng trên *cùng* `paper` và 1 ô trên `second`, kiểm tra `queue_edge_proposals` chỉ xếp hàng cặp khác bài báo (không ghép 2 ô của cùng `paper`), và kiểm tra với 20 bài giả lập tổng số job `<= 20 * 8`.

- [x] **Step 2: Chạy pytest để xác nhận test mới FAIL**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t3-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/integration/ai/test_ai_active_learning.py tests/integration/ai/test_ai_graph.py -p no:cacheprovider --basetemp $bt -v
```
Expected: FAIL (`fit` bị gọi 2 lần và `queue_edge_proposals` ghép cả cặp cùng `paper` lẫn toàn bộ $O(N^2)$ cặp).

- [x] **Step 3: Cài đặt tối ưu hóa trong `active_learning.py`, `jobs.py`, `app.py`, `evidence_graph.py` và `ai_evaluation.py`**

1. `active_learning.py`:
   - Tải toàn bộ `SELECT duplicate_id, canonical_id FROM paper_aliases` của dự án vào 1 `dict` trong bộ nhớ để giải quyết bí danh trong $O(1)$ thay vì chạy `17.000` câu SQL lẻ.
   - Tính `decision_ids = json.dumps([row[0] for row in training])` và kiểm tra dòng mới nhất trong `ai_queue_orders` ngay trước khi đọc `screening_inputs.paper_metadata`: nếu `previous` tồn tại, `previous[0] == decision_ids`, và tập `json.loads(previous[1])` khớp tập `unread`, trả về ngay danh sách đã lưu mà không dựng lại `TfidfVectorizer`/`LogisticRegression`.
   - Khởi tạo `LogisticRegression(random_state=42, class_weight="balanced")`.
2. `jobs.py` & `app.py`: Thêm tham số `limit: int | None = None` vào `list_project_jobs` (dừng vòng lặp ngay khi đủ `limit` kết quả khớp dự án); trên màn hình `"Tác vụ"` của `app.py`, truyền `limit=300` để chống đơ selectbox khi có `17.000` job.
3. `evidence_graph.py`: Bổ sung `paper_id` vào tuple trả về nội bộ (hoặc tra cứu từ `evidence` trong `_eligible`), viết `_candidate_pairs(..., max_neighbors=8)` bỏ qua `left_paper == right_paper` và chọn đối xứng top-8 láng giềng có độ tương đồng cao nhất cho mỗi đoạn; dùng chung trong `propose_edges` và `queue_edge_proposals`.
4. `ai_evaluation.py`: Dùng `LogisticRegression(random_state=42, class_weight="balanced")` ở dòng `65`; chuẩn hóa `_norm_value(s) = " ".join(str(s).split()).casefold()` ở dòng `201–207` và tính `valid_prediction = any(p["status"] != "invalid_quote" and _norm_value(p["value"]) == _norm_value(expected_value) for p in predictions)`.

- [x] **Step 4: Chạy lại các bộ test AI & Scale để xác nhận PASS và đo thời gian chạy**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t3-pass-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/integration/ai/test_ai_active_learning.py tests/integration/ai/test_ai_graph.py tests/integration/ai/test_ai_measured_workflow.py tests/integration/core/test_scale.py -p no:cacheprovider --basetemp $bt -v
```
Expected: PASS `100%`.

---

### Task 4: Đồng bộ Độ mới Kiểm định, `think=False`, Truy vấn Thẳng `ai_passage_fts` & Quy tắc `GAP` SWT302 (`#8`, `#9`, `#11`, `#14`)

**Files:**
- Modify: `src/slr_engine/workflows/review/stages.py:23-30`
- Modify: `src/slr_engine/workflows/reporting/quality.py:241-270, 376-383, 440-475`
- Modify: `src/slr_engine/ai/retrieval.py:255-272`
- Modify: `src/slr_engine/workflows/screening/automation.py:251`, `src/slr_engine/workflows/extraction/extraction.py:91`, `src/slr_engine/ai/agents/critic.py:76`, `src/slr_engine/workflows/synthesis/synthesis.py:203, 316, 364`, `src/slr_engine/ai/evidence_graph.py:116, 218`, `src/slr_engine/workflows/protocol.py:284`
- Create: `tests/unit/core/test_quality_and_fts_fixes.py`

**Interfaces:**
- Consumes: Bảng `stage_reviews`, `ai_passage_fts`, `evidence_values`, `research_gaps`.
- Produces:
  - `quality.py:readiness` dùng `>= review["created_at"]` khớp `stages.py:review_freshness`; `stages.py:record_review` đảm bảo mốc `created_at` mới luôn lớn hơn mốc input hiện có ít nhất `1 microsecond` nếu đồng hồ hệ thống trả cùng tick.
  - `quality.py:gap_report`: bổ sung trường `"verified_solved_evidence_ids"` (chỉ tính bài giải quyết gap khi paper đó có `Tin cậy` thuộc `("cao", "vừa")` và ô kết quả có `numeric_result_verified == 1`), dùng danh sách đã xác minh này để tính `"strength"`, và trong chế độ `"SWT302 W7"` bổ sung cảnh báo/vấn đề `"nền yếu"` khi `"low_confidence_foundation"` là `True`.
  - `retrieval.py:hybrid_search_details`: truy vấn thẳng `ai_passage_fts` trên `db.connection` khi bảng này tồn tại và khả dụng.

- [x] **Step 1: Viết failing tests trong `tests/unit/core/test_quality_and_fts_fixes.py`**

Kiểm tra đủ 3 trường hợp cụ thể:
1. Gán `source_runs.created_at == stage_reviews.created_at` $\rightarrow$ cả `review_freshness(...)["discovery"]` và `readiness(snapshot["content"])` đều báo giai đoạn `discovery` cần kiểm định lại.
2. Trong `gap_report`, một bài được đưa vào `solved` nhưng có `Tin cậy == "Thấp"` hoặc `numeric_result_verified == 0` không làm mất trạng thái `"strong_candidate"` của gap có $\ge 3$ nhóm tác giả, và được liệt kê vào `"unverified_solved_evidence_ids"`.
3. Sau `index_document`, `hybrid_search_details` lấy thứ tự từ khóa trực tiếp từ `ai_passage_fts` mà không cần mở `sqlite3.connect(":memory:")` (kiểm chứng bằng `monkeypatch` chặn `sqlite3.connect` trong lúc gọi `hybrid_search_details`).

- [x] **Step 2: Chạy pytest để xác nhận 3 test FAIL**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t4-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_quality_and_fts_fixes.py -p no:cacheprovider --basetemp $bt -v
```
Expected: FAIL cả 3 test.

- [x] **Step 3: Cài đặt bản vá trong `stages.py`, `quality.py`, `retrieval.py` và thêm `"think": False` đồng bộ**

1. `stages.py` & `quality.py`: Trong `record_review`, lấy `now_dt = datetime.now(timezone.utc)`; nếu mốc dữ liệu hiện tại của `stage` `>= now_dt.isoformat()`, cộng `timedelta(microseconds=1)` vào mốc của `latest_input`. Đổi `>` thành `>=` tại `quality.py:379`.
2. `quality.py:gap_report`: Kiểm tra từng `item_id` trong `solved_ids` xem paper tương ứng có `Tin cậy` là `Cao`/`Vừa` và có ô kết quả `numeric_result_verified` hay không; tách `"verified_solved_evidence_ids"` và `"unverified_solved_evidence_ids"`, tính `"strength": "strong_candidate" if count >= 3 and not verified_solved else "weak_or_needs_review"`, và thêm cảnh báo `"nền yếu"` khi `low_confidence_foundation` bật ở cấu hình `SWT302 W7`.
3. `retrieval.py`: Tại dòng `259–270`, nếu `ai_passage_fts` tồn tại trên `db.connection`, truy vấn `SELECT passage_id FROM ai_passage_fts WHERE ai_passage_fts MATCH ? ORDER BY bm25(ai_passage_fts), passage_id` rồi lọc `[pid for pid in ... if pid in candidates][:k]`; chỉ fallback sang `:memory:` nếu chưa có `ai_passage_fts`.
4. Thêm `"think": False` vào các payload `/api/generate` trong `automation.py`, `extraction.py`, `critic.py`, `synthesis.py` (3 chỗ), `evidence_graph.py` (2 chỗ), và `protocol.py`.

- [x] **Step 4: Chạy lại test để xác nhận PASS**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t4-pass-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_quality_and_fts_fixes.py tests/integration/test_acceptance_core.py tests/integration/ai/test_ai_end_to_end.py -p no:cacheprovider --basetemp $bt -v
```
Expected: PASS `100%`.

---

### Task 5: Hạ tầng Test, Boolean AST, Chống Nhân bản PDF Nhập tay, Gỡ `pdfplumber` & Tách Gọn `ui/app.py` (`#12`, `#13`, `#15`, `#16`, `#17`, `#18`)

**Files:**
- Modify: `tests/support/processes.py:25-29`
- Modify: `tests/integration/ai/test_ai_live_ollama.py:16`
- Modify: `src/slr_engine/workflows/search/boolean_ast.py:130-156`
- Modify: `src/slr_engine/workflows/extraction/documents.py:241-265`
- Modify: `src/slr_engine/core/backup.py:74-84`
- Modify: `pyproject.toml:16`
- Modify: `src/slr_engine/ui/app.py:112-707`
- Create: `tests/unit/core/test_boolean_and_transcription_fixes.py`

**Interfaces:**
- Consumes: `BooleanSyntaxError` trong `boolean_ast.py`, `transcribe_page` trong `documents.py`, `backup`/`restore` trong `backup.py`.
- Produces:
  - `boolean_ast.py`: `(A OR )`, `(A AND )`, `(NOT )` đều ném `BooleanSyntaxError` với thông báo `"Thiếu toán hạng sau toán tử ..."`.
  - `documents.py:transcribe_page`: tái sử dụng trực tiếp đường dẫn file `original["path"]` thay vì chép mới `<uuid>.pdf`, đồng thời `backup.py:restore` ánh xạ `documents.path` về `<root_source_doc_id>.pdf` khi bản ghi thuộc chuỗi `document_transcriptions`.
  - `ui/app.py`: tách `render_stage` (`595` dòng) thành các hàm riêng theo từng màn hình (`_render_overview_stage`, `_render_protocol_stage`, `_render_discovery_stage`, `_render_screening_or_evidence_stage`, `_render_crosscheck_stage`, `_render_synthesis_stage`, `_render_validation_stage`, `_render_jobs_stage`, `_render_export_stage`) giữ nguyên 100% nhãn widget và hành vi E2E.

- [x] **Step 1: Viết failing tests trong `tests/unit/core/test_boolean_and_transcription_fixes.py`**

```python
from __future__ import annotations
from pathlib import Path
import pytest
from slr_engine.core.backup import backup, restore
from slr_engine.core.store import open_store
from slr_engine.workflows.extraction.documents import attach_pdf, latest_document, transcribe_page
from slr_engine.workflows.search.boolean_ast import BooleanSyntaxError, parse_boolean_query
from tests.integration.test_acceptance_core import FIXTURES, import_csv, study
from slr_engine.workflows.search.discovery import list_papers


@pytest.mark.parametrize("expr", ["(vqa OR )", "(vqa AND )", "(NOT )"])
def test_boolean_missing_operand_before_rparen_gives_clear_error(expr):
    with pytest.raises(BooleanSyntaxError, match="Thiếu toán hạng sau toán tử"):
        parse_boolean_query(expr)


def test_transcribe_page_reuses_pdf_file_and_survives_backup_restore(study, isolated_data_dir, tmp_path):
    db, project, revision, _ = study
    import_csv(study)
    paper = list_papers(db, project, revision)[0]["id"]
    orig_doc = attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
    orig_path = Path(latest_document(db, paper)["path"])
    trans_doc = transcribe_page(db, project, paper, 1, "Manual page 1 text", "researcher")
    assert trans_doc != orig_doc
    assert Path(latest_document(db, paper)["path"]) == orig_path
    pdf_files = list((isolated_data_dir / "projects" / project / "documents").glob("*.pdf"))
    assert len(pdf_files) == 1
    archive = tmp_path / "transcribed-backup.zip"
    restored_dir = tmp_path / "restored-store"
    backup(isolated_data_dir, archive)
    restore(archive, restored_dir)
    with open_store(restored_dir) as recovered:
        doc = latest_document(recovered, paper)
        assert doc["id"] == trans_doc
        assert Path(doc["path"]).is_file()
        assert doc["pages"][0] == "Manual page 1 text"
```

- [x] **Step 2: Chạy pytest để xác nhận test mới FAIL**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t5-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit/core/test_boolean_and_transcription_fixes.py -p no:cacheprovider --basetemp $bt -v
```
Expected: FAIL (`BooleanSyntaxError` báo sai mẫu thông báo và `len(pdf_files) == 2`).

- [x] **Step 3: Cài đặt các chỉnh sửa cho `#12, #13, #15, #16, #17, #18`**

1. `processes.py:27`: Cho phép `allowed_roots = (Path(tempfile.gettempdir()).resolve(), (ROOT / "tmp").resolve())` và kiểm tra `any(self.data_dir.is_relative_to(r) for r in allowed_roots)`.
2. `test_ai_live_ollama.py:16`: Đổi gán cứng thành `os.environ.setdefault("SLR_OLLAMA_BASE_URL", "http://127.0.0.1:11434")`.
3. `boolean_ast.py`: Tại `_parse_or` (`L132`), `_parse_and` (`L142`) và `_parse_not` (`L152`), kiểm tra `if self.peek() is None or self.peek().kind == "RPAREN":`.
4. `documents.py` & `backup.py`: Trong `transcribe_page`, giữ `path = Path(original["path"])` mà không ghi file `<uuid>.pdf` mới (và không xóa `path` trong `except` vì đó là file gốc!). Trong `backup.py:restore`, tải map `trans_sources = dict(connection.execute("SELECT document_id, source_document_id FROM document_transcriptions").fetchall())`, truy ngược chuỗi `root_doc_id` về tài liệu gốc có file `<root_doc_id>.pdf` trên đĩa để cập nhật `documents.path`.
5. `pyproject.toml`: Xóa dòng `"pdfplumber",` khỏi `dependencies`.
6. `ui/app.py`: Tách thân `render_stage` thành các hàm con rõ ràng theo từng màn hình kèm bảng ánh xạ dispatch mà không đổi bất kỳ `key`, nhãn hiển thị hay thứ tự widget nào.

- [x] **Step 4: Chạy kiểm thử unit + compatibility (không cần gán tay biến `TEMP` nữa!)**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-t5-pass-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest tests/unit tests/integration/core/test_repository_compatibility.py -p no:cacheprovider --basetemp $bt -v
```
Expected: PASS `100%` (bao gồm `test_repository_compatibility.py` chạy thẳng với `--basetemp tmp/...` và `test_mac_distribution.py`).

---

### Task 6: Chạy Cổng Hồi quy Toàn diện & Đồng bộ Bộ nhớ `_research_intelligence/`

**Files:**
- Modify: `_research_intelligence/QUALITY_AUDIT.md`
- Modify: `_research_intelligence/NEXT_ACTIONS.md`
- Modify: `_research_intelligence/FILE_MANIFEST.jsonl`
- Modify: `_research_intelligence/FILE_KNOWLEDGE_INDEX.jsonl`
- Modify: `_research_intelligence/SYMBOL_INDEX.jsonl`
- Modify: `_research_intelligence/DEPENDENCY_GRAPH.json`
- Modify: `_research_intelligence/READING_STATE.json`

**Interfaces:**
- Consumes: Toàn bộ mã nguồn và test đã cập nhật ở Task 1–5; `.agents/skills/slr-dev-verify/scripts/verify_harness.py`.
- Produces: Toàn bộ suite offline `-m "not live"` xanh `100%`, `verify_harness.py` (`exit 0`), `check_staleness.py` (`exit 0`).

- [x] **Step 1: Chạy trọn bộ kiểm thử offline toàn dự án (`unit` + `integration` + `e2e`, `-m "not live"`)**

Run:
```powershell
$env:PYTHONPATH = (Resolve-Path "src").Path
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location) ".venv\playwright-browsers"
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$bt = Join-Path (Resolve-Path "tmp").Path ("fix-final-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest -m "not live" -p no:cacheprovider --basetemp $bt -v
```
Expected: `100%` bài kiểm thử offline đều PASS (`0 failed`), xác nhận không làm gãy bất kỳ luồng E2E Classic Mac hay tích hợp cũ nào.

- [x] **Step 2: Đánh dấu hoàn thành kế hoạch & Tái lập chỉ mục `_research_intelligence/`**

1. Đánh dấu `- [x]` các bước đã xong trong `docs/superpowers/plans/2026-12-06-quality-audit-remediation.md`.
2. Cập nhật trạng thái đã khắc phục (`RESOLVED`) cho 18 mục kỹ thuật trong `_research_intelligence/QUALITY_AUDIT.md` và cập nhật `_research_intelligence/NEXT_ACTIONS.md` (chuyển trọng tâm sang thực nghiệm `EXP-07`).
3. Chạy script đồng bộ lại mã băm `SHA-256`, `SYMBOL_INDEX.jsonl`, `DEPENDENCY_GRAPH.json`, `FILE_MANIFEST.jsonl`, `FILE_KNOWLEDGE_INDEX.jsonl` và `READING_STATE.json` cho toàn bộ tệp đã sửa/thêm mới.

- [x] **Step 3: Chạy cổng kiểm định Harness & Staleness**

Run:
```powershell
.\.venv\Scripts\python.exe _research_intelligence/checkpoints/check_staleness.py
.\.venv\Scripts\python.exe .agents/skills/slr-dev-verify/scripts/verify_harness.py
```
Expected: Cả hai lệnh thoát với mã `0` (`"stale": [], "missing": []` và `"ok": true, "error_count": 0`).

- [x] **Step 4: Kiểm tra `git status --short` & `git diff --stat` (tuân thủ cấm tự động commit)**

Run:
```powershell
git status --short
git diff --stat
```
Expected: Mọi thay đổi gọn sạch, không có file tạm lọt vào `src/` hay `dist/`. Báo cáo kết quả đầy đủ và dừng lại chờ người dùng review trước khi `git commit`.
