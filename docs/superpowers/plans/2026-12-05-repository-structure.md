# Repository Structure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Tổ chức lại SLR Engine theo nghiệp vụ và công cụ AI, giữ hành vi hiện tại, khả năng đọc dữ liệu cũ và cách chạy trên Windows.

**Architecture:** Một package Python với core/, workflows/, ai/ và ui/. Di chuyển module nguyên vẹn theo bảng ánh xạ; cập nhật mọi nơi gọi trong cùng bước để không để lại nhánh chạy dở. Worker tiếp tục là điểm đăng ký handler; không thêm tầng, dịch vụ hoặc dependency.

**Tech Stack:** Python >=3.11, setuptools, Streamlit, SQLite, pytest, Playwright Chromium và PowerShell; dùng các phiên bản đã khóa trong repo.

**Spec:** [Thiết kế đã duyệt](../specs/2026-12-05-repository-structure-design.md). Đọc cả thiết kế và kế hoạch trước khi thực hiện.

## Global Constraints

- “Đây vẫn là một ứng dụng Python, một giao diện Classic và một kho dữ liệu nghiên cứu.”
- “Không thêm tính năng AI, nguồn tìm kiếm hay dependency. Không xóa dữ liệu, bản nghiệm thu, bản phát hành hoặc backup phục hồi.”
- “Tên job kind, key, payload, model identity, prompt hash và cấu trúc snapshot không được đổi.”
- “Không giữ package workflow/ cũ làm lớp chuyển tiếp sau khi kiểm chứng”.
- “Không di chuyển hoặc xóa trực tiếp worktree, không tái tạo .venv để sắp xếp thư mục.”
- “Không đổi ACL hoặc lấy quyền sở hữu” thư mục .pytest_cache.
- “Không push, không triển khai lên dịch vụ bên ngoài trong đợt này.”
- Thực hiện trên main; bảo toàn skills/, docs/screen-spec.md và mọi tệp riêng chưa commit. Không dùng git add ., reset --hard hoặc git clean.
- Giữ core.worker và ui/app.py làm đường vào hiện tại; giữ schema, prompt, chữ hiển thị và assertion. Không thay thuật toán trong lúc đổi cấu trúc.

## Review Focus

1. Job và snapshot do ai.17 tạo trong thư mục có dấu: worker mới xử lý đúng một lần, giữ ID/key/payload và đọc nguyên snapshot — kiểm ở Task 1 và chạy lại ở Task 3.
2. Import trong hàm, from-package import nhiều module, monkeypatch và hằng ROOT đổi độ sâu: collection đầy đủ, test dùng đúng nguồn/fixture — kiểm ở Task 3.
3. Mã cài đặt vô tình lấy module/CSS từ repo: wheel và bản giải nén import từ chính vị trí của chúng, giao diện tải được — kiểm ở Task 4.
4. Link tương đối trong HTML/Markdown, đặc biệt hồ sơ lịch sử: link hiện hành truy cập được, số liệu/hash/đường dẫn mô tả lịch sử nguyên vẹn — kiểm ở Task 2 và Task 4.
5. Thử worker/app vô tình mở kho nghiên cứu thật hoặc để lại tiến trình: dùng thư mục tạm có marker, fake service và kiểm tra dừng đúng PID — kiểm ở Task 1 và Task 4.

## Bản đồ tệp và giao diện dùng chung

Đổi tiền tố `src/slr_engine/workflow/` thành các thư mục bên dưới, giữ basename:

| Đích trong src/slr_engine/ | Các file nguồn |
| --- | --- |
| workflows/ | protocol.py |
| workflows/search/ | discovery.py, source_adapters.py, boolean_ast.py, dedup.py, snowball.py |
| workflows/screening/ | screening.py, automation.py, v2.py, crosscheck.py |
| workflows/extraction/ | documents.py, evidence.py, extraction.py |
| workflows/synthesis/ | synthesis.py, rubric.py |
| workflows/review/ | stages.py, review_notes.py, team_import.py |
| workflows/reporting/ | quality.py, snapshot.py, exporting.py |
| ai/ | active_learning.py, evidence_graph.py, rag.py, reranking.py, retrieval.py |
| ai/agents/ | agent_runs.py, critic.py |
| ai/evaluation/ | ai_evaluation.py, evaluation_sets.py, retrieval_evaluation.py |

Các package mới có __init__.py tối thiểu, không eager import. Giữ core/, ui/, ui/mac/styles.css, tests/conftest.py, tests/support/, tests/fixtures/ và tests/e2e/ ở vị trí cũ. Phần còn lại của ánh xạ tài liệu và test được chỉ rõ trong Task 2–3.

Các API đang tồn tại phải giữ nguyên chữ ký:

```python
open_store(root: Path) -> Store
create_project(db: Store, title: str) -> ProjectId
save_draft(db: Store, project_id: str, content: dict, *, parent_id: str | None = None, reason: str = '') -> str
approve_protocol(db: Store, revision: str, actor: str) -> dict
start_openalex_search(db, project_id: str, revision: str, query: str, *, purpose: str = 'main', reviewer: str = '', reason: str = '', scope: str = 'official') -> str
create_snapshot(db, revision: str) -> str
run_next(db, handlers: dict) -> bool
```

Không thêm API công khai để phục vụ việc di chuyển. Các kiểm tra cấu trúc, hash, link và gói được viết dưới dạng script nghiệm thu dùng một lần trong thư mục bằng chứng, không đưa thêm công cụ vận hành vào scripts/.

Store và ProjectId ở bảng trên là các kiểu hiện có trong core.store/core.types. Phương pháp thực hiện được giữ theo lựa chọn trước đó của người dùng: thực hiện trực tiếp trong phiên, rồi một lượt rà soát độc lập cuối. Khi bắt đầu thực thi, dùng superpowers:executing-plans; không chia các module đang phụ thuộc chéo cho nhiều agent sửa đồng thời.

## Chuẩn bị môi trường khi bắt đầu thực thi

Trong PowerShell ở D:\project\slr-engine, dùng Python .venv hiện có. Tạo một thư mục bằng chứng mới; không ghi đè lượt cũ:

```powershell
$env:PYTHONPATH=(Resolve-Path src).Path
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PLAYWRIGHT_BROWSERS_PATH=Join-Path (Get-Location) '.venv/playwright-browsers'
$env:TEMP=Join-Path (Get-Location) 'tmp'
$env:TMP=$env:TEMP
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$evidence=Join-Path 'artifacts/test-runs' ('20261205-structure-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $evidence | Out-Null
$testRoot=Join-Path $env:TEMP ([guid]::NewGuid().ToString('N'))
```

Dùng `-p no:cacheprovider` để không ghi vào cache đang bị khóa. Mỗi lượt test sau dùng basetemp GUID mới. Chỉ chạy offline; không cần tải dependency hoặc browser mới nếu môi trường hiện có vẫn hoạt động.

### Task 1: Khóa mốc và kiểm tra tương thích dữ liệu trước di chuyển

**Files:**
- Create: tests/fixtures/slr/compatibility/ai17-workspace.zip, expected.json, README.md.
- Create/Test: tests/integration/core/test_repository_compatibility.py và tests/integration/core/__init__.py.
- Create: $evidence/baseline.json, module-map.json, collection-before.txt và các script nghiệm thu dùng một lần.

**Interfaces:**
- Consumes: các API hiện tại trong bảng chữ ký, core.backup.backup(source: Path, destination: Path), tests.support.fake_services.FakeServices và tests.support.processes.start_test_app(data_dir, port, env).
- Produces: ZIP kho tổng hợp ai.17 bất biến; expected.json có runtime_commit, fixture_sha256, project_id, revision_id, batch_id, job_id, job_kind, job_key, payload, snapshot_id, snapshot_content, schema và expected_doi. Task 3 dùng lại đúng fixture này, không tạo lại bằng mã mới.

- [x] **Step 1:** Kiểm tra main, ghi HEAD, danh sách tệp tracked/untracked và hash các tệp riêng được bảo vệ. Nếu có thay đổi tracked mới ngoài kế hoạch, xác định phạm vi trước khi chỉnh; không ghi đè. Chụp hash 52 file Python/CSS hiện hành, schema.py, requirements*, pyproject, tài liệu nguồn, các hằng PROMPT/PROMPT_HASH, registry job kind và đồ thị import AST vào baseline.json. Lưu ánh xạ 31 module nghiệp vụ trong module-map.json theo bảng trên; đối chiếu số lượng thực tế, không đoán.
- [x] **Step 2:** Chạy `.venv/Scripts/python.exe -m pytest tests --collect-only -q -p no:cacheprovider` lưu collection-before.txt. Mốc dự kiến là 61 ca offline và 1 live bị loại; nếu khác, giải thích theo HEAD thực tế trước khi tiếp tục. Ghi test ID, marker và tên test để sau này so sánh khi đường dẫn thay đổi.
- [x] **Step 3:** Trước khi di chuyển mã, tạo kho tổng hợp có marker trong tmp GUID: tạo project, protocol Tùy chỉnh với rq='Synthetic compatibility RQ', sources=['OpenAlex'], search_string='compatibility', inclusion=['eligible'], exclusion=['excluded'], branches=[{'id':'B1','description':'eligible'}]; duyệt bằng actor='synthetic'. Gọi start_openalex_search với query='compatibility', tạo snapshot rồi đóng DB và backup bằng core.backup. Không chạy worker lúc tạo fixture; lưu đúng job pending và dữ liệu kỳ vọng trong expected.json. Không có URL dịch vụ thật, khóa API, PDF hoặc dữ liệu riêng. README ghi commit/hash nguồn tạo fixture và cách tạo; ZIP không được tái sinh sau Task 3 để làm test xanh.
- [x] **Step 4:** Viết `test_ai17_pending_search_and_snapshot_survive_reorganization(isolated_data_dir, fake_services)` trong file test mới. Khôi phục ZIP vào thư mục con mới có tên 'Kho cũ có dấu' dưới isolated_data_dir, tạo marker, rồi kiểm SQL schema, protocol đã duyệt, snapshot ID/content và pending job kind/key/payload bằng expected.json. FakeServices trả một kết quả OpenAlex với DOI '10.5555/compatibility.1', count=1, next_cursor=None; dùng mẫu quota/rate-limit trong test_ai_acquisition.py và khóa tổng hợp như bộ test hiện có.
- [x] **Step 5:** Test mở worker thật qua start_test_app với SLR_ENGINE_DATA trỏ bản khôi phục, chỉ localhost fake endpoints. Đợi job_id thành done trong tối đa 120 giây; assert đúng 1 paper có DOI trên, 1 search_pages cho batch_id/cursor='*', key/payload không đổi, snapshot cũ nguyên vẹn và schema không đổi sau open_store. Khởi động lại app/worker lần hai và xác nhận không thêm paper/search_page. Luôn close() cả hai lần trong finally; sau close kiểm tất cả process đã poll() khác None. Không thêm sleep tùy ý hoặc bỏ assertion để né lỗi.
- [x] **Step 6:** Chạy test mới và tests/integration/test_recovery.py bằng pytest, basetemp riêng, JUnit trong $evidence. Test phải đạt trên mã cũ trước khi di chuyển: đây là kiểm tra đặc tính cần bảo toàn, không phải tính năng mới nên không cố tạo một lần đỏ giả. Ghi tổng ca mới tăng đúng 1.
- [x] **Step 7:** Commit riêng fixture/test bằng danh sách đường dẫn chính xác: `test: freeze pre-reorganization workspace compatibility`. Không stage artifacts hoặc tmp.

### Task 2: Gom tài liệu và sửa đường dẫn đóng gói liên quan

**Files:**
- Move: SLR_Multi_Agent_Architecture.md → docs/architecture/SLR_Multi_Agent_Architecture.md.
- Move: docs/windows-install.md → docs/guides/windows-install.md.
- Move: week6_full.html, week7_full.html, week7_full_content.md → references/coursework/ với cùng basename.
- Create: docs/README.md, docs/architecture/repository-structure.md.
- Modify: README.md, scripts/package.ps1, các link thực sự trỏ tới 5 tài liệu vừa di chuyển trong docs/ đã được theo dõi bởi Git.
- Verify: $evidence/check-document-links.py và document-links.json.

**Interfaces:**
- Consumes: đường dẫn tài liệu trong thiết kế, baseline hash của Task 1.
- Produces: vị trí tài liệu đích ổn định, chỉ mục và allowlist package dùng được trước/sau khi module chuyển. Các liên kết module trong hướng dẫn cấu trúc phải ghi rõ 'cấu trúc đích, đang chuyển đổi' đến khi Task 3 hoàn tất.

- [x] **Step 1:** Kiểm kê link Markdown và thuộc tính src/href HTML của 5 nguồn trước khi di chuyển; ghi các link đã hỏng sẵn. Dùng Move-Item -LiteralPath sau khi xác minh nguồn/đích tuyệt đối nằm trong repo; không di chuyển nguyên docs/ hoặc skills/.
- [x] **Step 2:** Viết docs/README.md dẫn tới hướng dẫn Windows, kiến trúc, Classic, testing, acceptance, maintenance và specs/plans. Viết repository-structure.md gồm cây đích, bảng module, cách chọn workflows so với ai, ngoại lệ core.worker và chính sách dữ liệu/artifact. Không đưa tài liệu chưa tracked của người dùng vào commit.
- [x] **Step 3:** Sửa link theo vị trí file chứa link, cả link Markdown có nhãn và link ảnh/src HTML nội bộ nếu có. Đặc tả MVP phải truy cập được cả kiến trúc lẫn ba nguồn Week 6/7. Với báo cáo lịch sử, chỉ sửa link điều hướng; không thay text mô tả môi trường, hash, số liệu hoặc ngày đã chạy. Lưu diff kiểm chứng riêng với baseline.
- [x] **Step 4:** Cập nhật allowlist package: dùng docs/guides/windows-install.md; thêm docs/architecture/repository-structure.md và docs/architecture/SLR_Multi_Agent_Architecture.md; kèm cả 3 file references/coursework để đóng các link nguồn của đặc tả MVP. Không đóng docs/README.md vốn trỏ tới nhiều tài liệu chỉ có trong repo. Với link tới hồ sơ không đóng kèm, ghi rõ chỉ có trong repo thay vì để một link tương đối giả. Giữ ba script, src .py/.css và các tài liệu trước đó; không thêm tệp ngoài allowlist.
- [x] **Step 5:** Chạy script nghiệm thu link: giải mã URL, bỏ anchor/query khi kiểm đích cục bộ, bỏ http/mailto và không gọi mạng. Assert tất cả link hiện hành tới file chuyển tồn tại, link nội bộ của nguồn hoạt động hoặc được ghi nhận là lỗi có sẵn; hash nguồn bằng baseline nếu chỉ move. Assert git diff báo cáo lịch sử không đổi dữ kiện. Chưa tuyên bố toàn bộ link trong hồ sơ cũ đều hoạt động nếu chúng mô tả artifact chỉ có ở worktree lịch sử.
- [x] **Step 6:** Kiểm cú pháp PowerShell package.ps1 bằng Parser.ParseFile; kết quả không có ParseError. Commit đúng các file move/chỉnh: `docs: organize architecture guides and coursework references`.

### Task 3: Di chuyển module và test trong một thay đổi thống nhất

**Files:**
- Move: toàn bộ 31 module theo bảng ánh xạ; bỏ src/slr_engine/workflow/__init__.py sau khi không còn caller, tạo __init__.py của các package đích.
- Modify: src/slr_engine/core/worker.py, src/slr_engine/ui/app.py, src/slr_engine/ui/panels.py và tất cả import giữa các module đã chuyển.
- Move: tests/test_project.py → tests/unit/core/test_project.py; tests/integration/test_ai_*.py → tests/integration/ai/; test_recovery.py và test_scale.py → tests/integration/core/.
- Create: tests/unit/__init__.py, tests/unit/core/__init__.py, tests/integration/ai/__init__.py; giữ marker core/ tạo ở Task 1.
- Modify: import/monkeypatch/path fixture trong tests/; docs/testing/tooling.md và hướng dẫn có lệnh test hiện hành; .github/workflows/windows.yml hoặc pyproject.toml chỉ khi phát hiện đường dẫn cần đổi.
- Verify: $evidence/verify-module-migration.py, migration-check.json, collection-after.txt.

**Interfaces:**
- Consumes: module-map.json, đồ thị AST, prompt/job/schema baseline, test fixture Task 1, tài liệu Task 2.
- Produces: đường import workflows.* và ai.* theo bảng; API hàm giữ nguyên, core.worker.main() và đường chạy Streamlit giữ nguyên. Không còn import slr_engine.workflow cũ trong mã thực thi hoặc test.

- [x] **Step 1:** Ghi baseline collection có thêm 1 test compatibility. Không chạy app trên mã chuyển dở. Di chuyển tất cả module theo ánh xạ, tạo package marker tối thiểu; không tách thân hàm hoặc đổi tên API.
- [x] **Step 2:** Cập nhật import và monkeypatch theo module-map. Đặc biệt `from slr_engine.workflow import evidence_graph, rag, retrieval` chuyển sang ai; câu import trộn nhiều nhóm phải tách thành từng package đúng. Cập nhật import trong hàm và registry trong core.worker; giữ chính xác 13 job kind hiện có, không hardcode đổi payload để thích nghi với đường module.
- [x] **Step 3:** Di chuyển test theo danh sách Files. Thay các ROOT tính theo độ sâu cũ, nhất là test_recovery.py; dùng ROOT hiện có từ tests.support.processes khi cần gốc repo. Fixture lấy từ ROOT/tests/fixtures; không sửa đáp án, marker live/offline, timeout nghiệp vụ hoặc xóa test. Cập nhật lệnh hiện hành dùng `pytest tests` hoặc `pytest tests/unit tests/integration tests/e2e`; không viết lại lệnh lịch sử như thể chúng đã chạy trên cấu trúc mới.
- [x] **Step 4:** Script kiểm chứng parse AST mọi Python và import module nghiệp vụ trong subprocess không có UI side effect. Quy tên mới về tên cũ rồi so sánh cạnh import với baseline; báo cạnh thêm/bớt và các chu trình mới, không coi các cạnh sẵn có là lỗi mới. So sánh chữ ký hàm, hằng prompt/hash, registry kind và schema. Chỉ thay đổi import, vị trí và marker được chấp nhận. Chạy `rg -n 'slr_engine\.workflow(\.|\b)' src tests scripts .github` — kỳ vọng không có kết quả (exit 1 của rg là thành công cho kiểm tra này).
- [x] **Step 5:** Chạy collect-only, chuẩn hóa đường dẫn test qua bảng ánh xạ và so sánh toàn bộ ID/marker với Task 1, bao gồm đúng 1 test compatibility mới; không mất hoặc trùng test. Chạy `.venv/Scripts/python.exe -m pytest tests/unit tests/integration -q -p no:cacheprovider --junitxml=<evidence>/core-after.xml --basetemp=<GUID mới>`; tất cả offline phải đạt, live vẫn bị loại. Worker compatibility dùng đúng ZIP ai.17 cũ và đúng expected.json cũ.
- [x] **Step 6:** Đổi ghi chú repository-structure.md từ 'đích đang chuyển đổi' thành 'hiện hành'. Kiểm `git diff --check`, diff schema/locks và các tệp riêng được bảo vệ. Commit toàn bộ di chuyển/import/test cùng lúc: `refactor: group SLR workflows and shared AI modules`.

### Task 4: Hồi quy giao diện, kiểm bản cài độc lập và bàn giao

**Files:**
- Verify existing: tests/e2e/test_acceptance_ui.py, test_classic_ai_workflow.py, test_classic_rq_pipeline.py, test_mac_shell.py.
- Create: $evidence/verify-release.py, package-check.json, full.xml, browser/ và handoff.json.
- Create: docs/maintenance/2026-12-05-repository-reorganization.md.
- Modify: README.md, docs/architecture/repository-structure.md, docs/testing/tooling.md nếu cần chốt hướng dẫn; scripts/package.ps1 thêm biên bản mới vào allowlist.
- Output ignored: dist/slr-engine-0.1.0-ai.18.zip và .sha256 nếu nhãn chưa tồn tại; wheel trong $evidence/wheels/.

**Interfaces:**
- Consumes: cấu trúc mới hoàn tất ở Task 3, baseline/fixture cũ và script package đã cập nhật.
- Produces: biên bản vị trí mới, bằng chứng kết quả từng lượt test, gói phát hành chưa ghi đè nhãn cũ và checksum; main có commit bàn giao cục bộ.

- [x] **Step 1:** Chạy một lượt toàn bộ offline bằng `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider --browser chromium --tracing retain-on-failure --output <evidence>/browser --junitxml=<evidence>/full.xml --basetemp=<GUID mới>`. Dự kiến 62 offline (61 cũ + 1 compatibility), 1 live bị loại; kiểm theo collection đã chốt thay vì ép con số nếu baseline thực tế khác. Không chạy đồng thời hai lượt browser trên máy này. Nếu lỗi thật, sửa và chạy lại phần ảnh hưởng; nếu timeout, lưu nguyên kết quả đầu và chỉ kiểm lại ca lỗi. Không gộp các lượt thành một kết quả xanh duy nhất.
- [x] **Step 2:** Đối chiếu đủ: RQ tới ZIP với snapshot mới, claims/evidence/hash; RAG và graph; lưu thông báo đánh giá; điều hướng Enter/Space; CSS Classic và viewport hẹp; khôi phục job cũ trên đường dẫn có dấu. Giữ các assertion hiện hành. Không thay đổi tiêu chuẩn nghiệm thu khoa học hoặc coi kiểm tra cấu trúc là đo chất lượng AI.
- [x] **Step 3:** Tạo wheel bằng `.venv/Scripts/python.exe -m pip wheel . --no-deps --no-build-isolation --wheel-dir <evidence>/wheels`. Cài wheel bằng `pip install --no-deps --target <tmp GUID>/installed <wheel>`; dùng dependencies .venv hiện có. Từ cwd tạm ngoài repo, đặt PYTHONPATH duy nhất tới installed rồi import từng module đích, core.worker và kiểm importlib.resources của slr_engine.ui.mac/styles.css. Assert __file__ đều nằm trong installed; không dùng editable source hoặc PYTHONPATH=src làm kiểm chứng wheel.
- [x] **Step 4:** Viết và chốt biên bản maintenance với bảng chuyển, baseline HEAD, nguồn fixture, kết quả thật từng lượt, giới hạn live và hướng khôi phục. Thêm đường dẫn biên bản vào allowlist. Hoàn tất tài liệu được đóng kèm trước khi tạo ZIP; ghi hash gói vào package-check.json/handoff.json riêng để tránh vòng lặp sửa tài liệu sau đóng gói.
- [x] **Step 5:** Xác nhận ai.18 chưa có; nếu đã có chọn số tiếp theo, không ghi đè ai.17 hoặc gói bất kỳ. Chạy `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/package.ps1 -Version 0.1.0-ai.18` với số đã chọn. Đối chiếu mọi .py/.css trong ZIP với main, CRC, SHA256 sidecar và 3 script chính xác. Assert không có workflow/ cũ, __pycache__, skills, tests, tmp, DB, khóa hoặc backup; mọi link tài liệu được đóng kèm trỏ đích có trong ZIP hoặc được ghi rõ chỉ có trong repo.
- [x] **Step 6:** Giải nén ZIP vào tmp GUID, parse AST và import từ cwd bản giải nén với PYTHONPATH chỉ là src của bản đó, kiểm __file__ nằm trong bản giải nén. Dùng cùng Python .venv để tránh tải lại phụ thuộc. Không dùng start_test_app hiện tại cho kiểm này vì nó hardcode ROOT/src của repo; viết script nghiệm thu mở đúng ui/app.py đã giải nén và core.worker bằng subprocess với cwd/path mới.
- [x] **Step 7:** Smoke cả wheel và ZIP trong hai thư mục dữ liệu có dấu, marker riêng dưới TEMP: cấu hình fake service, SLR_OFFLINE_TEST=1, SLR_ENGINE_DATA rõ ràng và khóa tổng hợp; health trả 200, giao diện Classic hiện, job tìm kiếm tổng hợp hoàn tất. Giới hạn khởi động 120 giây, tắt watcher. Luôn terminate/wait/kill chỉ PID do script tạo và đóng log trong finally; xác nhận không còn tiến trình con do lần smoke tạo. Không mở hoặc ghi kho USERPROFILE/SLR-Engine thật. Lưu đường import, PID, dữ liệu dùng và kết quả vào package-check.json.
- [x] **Step 8:** Chạy lại kiểm link Task 2 trên cấu trúc và nội dung ZIP cuối; `git diff --check`; xác nhận locks/schema không đổi và không còn tracked changes ngoài phạm vi. Một người rà soát độc lập đọc toàn bộ diff so với baseline, tập trung 5 Review Focus, trước khi chốt bàn giao. Xử lý phát hiện có căn cứ và chạy lại đúng kiểm tra bị ảnh hưởng. Commit các tài liệu/script cuối bằng danh sách rõ ràng: `docs: record repository reorganization verification`. handoff.json ghi commit cuối, hash gói, kết quả và giới hạn. Nếu phát hiện/sửa mã ở bước này, kiểm lại phần bị ảnh hưởng và đóng một nhãn gói mới, không giữ gói cũ như thể chứa bản sửa.

## Tạm dừng, phục hồi và báo cáo

- Có thể dừng sau mỗi task đã qua kiểm tra và commit. Task 3 là một đơn vị di chuyển thống nhất; nếu phải dừng giữa task, đánh dấu chưa hoàn tất, ghi file đã chuyển và không chạy ứng dụng cho tới khi import được cập nhật hết.
- Nếu lỗi cần khôi phục, xác minh trước các tệp đích không chứa thay đổi mới của người dùng; dùng commit và bảng ánh xạ để đảo riêng các thay đổi của task. Không xóa hoặc restore hàng loạt untracked files, kho dữ liệu hoặc worktree.
- Báo cáo cuối nêu vị trí mã/tài liệu mới, commit, kết quả từng lượt, gói và checksum, giới hạn còn lại. Không tuyên bố đã deploy hoặc toàn bộ test xanh khi còn ca chưa đạt.

## Tự rà soát kế hoạch

- Phạm vi tài liệu và nguồn: Task 2; toàn bộ 31 module và nhóm test: Task 3; tương thích dữ liệu/job: Task 1 và 3; nghiệm thu và bản cài: Task 4.
- Các API dùng lại đã được đối chiếu với mã hiện tại; không đề xuất API sản phẩm mới. Baseline/fixture được tạo trước di chuyển và giữ cố định.
- Cả 5 Review Focus có kiểm tra cụ thể trong task sở hữu chúng. Kiểm tra AST/hash/link là công cụ nghiệm thu dùng một lần; chỉ test tương thích dữ liệu được bổ sung vào regression suite.
- Không cần chia thành dự án độc lập: bốn task cùng phục vụ một thay đổi cấu trúc và đều có đầu ra kiểm chứng riêng. Chưa thực thi bất kỳ checkbox nào khi viết kế hoạch.

## Kết quả thực thi ngày 05/12/2026

Cả bốn task đã được thực hiện. Lượt tổng: 61 passed, 1 lỗi HTTP ở setup, 1 live bị loại; kiểm lại đúng ca lỗi đạt 1/1, không đổi mã hoặc assertion để né lỗi. Wheel ngoài checkout và ZIP ai.18 đã qua đối chiếu 61 file Python/CSS, import/CSS, liên kết tài liệu, giao diện Classic và worker thật với dữ liệu tổng hợp. Chi tiết tại biên bản maintenance và artifacts/test-runs/20261205-structure-c53f55524324441c83e096d248ee6db8/.

Rà soát độc lập tìm một khoảng trống kiểm tra, không tìm thấy lỗi runtime trong phần chuyển module: số bản ghi không chứng minh số lần nhận job. Đã bổ sung attempts=0 trước chạy, attempts=1 sau chạy và sau khởi động lại, cùng đúng một GET /works. Phép thử ép nhận lặp cho thấy test cũ vẫn đạt với attempts=2; test mới thất bại đúng assertion đó. Test tăng cường đạt với mã trước di chuyển và mã hiện tại; toàn bộ 53 unit/integration đạt lại trong 36,92 giây. Chỉ đổi test, nên gói ai.18 và mã sản phẩm không thay đổi. Bằng chứng riêng: review-fix-check.json và review-*.xml/log; không gộp các lượt thành một lượt tổng xanh.
