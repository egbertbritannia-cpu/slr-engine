# SLR Engine MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Xây và nghiệm thu ứng dụng Windows cho một người vận hành, từ đề tài hoặc RQ đến hồ sơ SLR và bản tổng hợp theo từng RQ.

**Architecture:** Python điều phối các bước và tác vụ có thể chạy tiếp. SQLite giữ phiên bản protocol, dữ liệu nguồn, quyết định, bằng chứng và snapshot. Trình duyệt mở giao diện Streamlit trên localhost, còn worker gọi Ollama và tiếp tục làm việc khi đóng tab.

**Tech Stack:** Python 3.11+, SQLite, Pydantic, Streamlit, Ollama, HTTPX, PyMuPDF, pytest, PowerShell và GitHub Actions. Đây là lựa chọn triển khai của kế hoạch.

**Spec:** [Đặc tả MVP đã duyệt trong hội thoại](../specs/2026-12-04-slr-engine-mvp-design.md). Đọc cùng [kiến trúc](../../architecture/SLR_Multi_Agent_Architecture.md), [Week 6](../../../references/coursework/week6_full.html) và [Week 7](../../../references/coursework/week7_full.html).

## Global Constraints

- Một người vận hành ứng dụng trên Windows qua trình duyệt. Giao diện chỉ lắng nghe localhost. Inference chạy trên máy với một model tại một thời điểm theo mặc định.
- Mẫu SWT302 W6–W7 và protocol có thể cấu hình cho đề tài khác. Khóa một phiên bản trước lượt tìm kiếm chính thức. Mọi lượt và kết quả gắn với phiên bản protocol.
- Người dùng duyệt theo lô ở V1, duyệt từng bài ở V2. Include và Unsure đi tiếp V2. Lượt V1 tự động trên tập thật cần xác nhận pilot đã đạt.
- Kiểm chéo SWT302 lấy khoảng 20% record V1, gồm cả giữ và loại. Bảng bằng chứng kiểm ít nhất 20% số bài, làm tròn lên, tối thiểu ba nếu đủ. Kiểm chéo qua file và giữ độc lập với AI.
- Bảng W7 có 10 cột. P1–P5 áp dụng cho bảng gộp. Mỗi giá trị hoặc nhận định chính thức truy được về nguồn đã duyệt. Gói chính thức yêu cầu đủ điều kiện của protocol.
- Gói xuất lưu đúng số liệu PRISMA, CSV, nguồn, nhánh trích dẫn và lịch sử. Các trạng thái thiếu dữ liệu và lỗi được ghi riêng. Việc sửa hoặc chạy lại giữ lịch sử.
- Bản đầu hỗ trợ tổng hợp định tính có cấu trúc. Soạn bản thảo paper, meta-analysis, tài khoản nhóm, đồng bộ trực tuyến, LitLens và OCR tự động nằm ngoài phạm vi.
- Chỉ dùng PDF được phép truy cập hoặc nhập. Trích đoạn và file nhập là dữ liệu. Kiểm thử và GitHub Release dùng dữ liệu mẫu có quyền phân phối.

## Review Focus

- Hai bản ghi có DOI khớp nhưng tiêu đề hoặc năm mâu thuẫn đáng kể vẫn giữ riêng cho đến khi duyệt. Task 4.
- Worker dừng ngay sau khi lưu đề xuất và trước lúc cập nhật tiến độ. Khởi động lại giữ một kết quả hợp lệ cho một tác vụ. Task 2.
- Một nhánh V1 không phù hợp trong khi nhánh khác chưa đủ thông tin. Đưa bài vào hàng đợi riêng với Unsure. Task 5.
- File kiểm chéo đến sau khi quyết định gốc đổi. Báo phiếu cũ và giữ quyết định hiện tại. Task 9.
- Một giá trị được dẫn từ trang của PDF đã thay thế. Giá trị cần duyệt lại và snapshot cũ vẫn truy được. Task 8.

---

## Cấu trúc, phụ thuộc và mốc bàn giao

| Vị trí | Trách nhiệm |
|---|---|
| `src/slr_engine/core/` | Các định danh và kiểu dùng chung, cơ sở dữ liệu, lịch sử, worker, Ollama |
| `src/slr_engine/workflow/` | Protocol, tìm kiếm, V1, V2, snowballing, bằng chứng, kiểm chéo, tổng hợp và xuất |
| `src/slr_engine/ui/` | Giao diện theo bước, gọi hàm workflow, hiển thị lý do thiếu hoặc bị chặn |
| `src/slr_engine/profiles/` | Mẫu SWT302, cấu hình mẫu chung và mẫu xuất course |
| `tests/` | Kiểm thử theo module, fixture có quyền chia sẻ và kiểm thử toàn luồng |
| `scripts/`, `.github/workflows/`, `docs/` | Chạy và đóng gói Windows, kiểm tra trên GitHub, hướng dẫn và biên bản nghiệm thu |

Làm lần lượt theo thứ tự task. Kết thúc Task 4 có thể lập protocol và nhập tập tìm kiếm. Kết thúc Task 8 có thể lọc, mở rộng theo trích dẫn và duyệt bằng chứng. Kết thúc Task 10 có đầy đủ luồng trong trình duyệt. Task 11 nghiệm thu và đóng gói.

Mỗi Task 1–10 có một vòng kiểm thử. Viết các ca nêu trong task, chạy lệnh đích để thấy lỗi do hành vi còn thiếu, xây chức năng, chạy lại để toàn bộ ca đích đạt rồi commit các file của task với thông điệp chỉ định. Sau mỗi mốc chạy `python -m pytest -q`. Lệnh chạy từ thư mục gốc. Khi bắt đầu triển khai, làm việc trong checkout GitHub của dự án, vì workspace lúc lập kế hoạch chưa có metadata Git.

Quy ước giao diện giữa module: `ProjectId`, `PaperId`, `RevisionId`, `RunId`, `JobId` và `SnapshotId` là chuỗi định danh bất biến. `db: Store` là kho SQLite. Các bản ghi nghiệp vụ có kiểu Pydantic, định nghĩa tại module sở hữu trừ các kiểu dùng chung ở `core/types.py`. Thử nghiệm thay thế bộ gọi HTTP và Ollama qua dependency injection. Tác vụ xuất chính thức phải kiểm tra lại snapshot và điều kiện ở lớp nghiệp vụ, kể cả khi giao diện đã vô hiệu hóa nút.

Mỗi task có giao diện phải nối màn hình mới vào `ui/app.py` trong cùng commit. Màn hình hiển thị đầu vào, số mục chờ, lịch sử và lý do bước chưa sẵn sàng. Mọi lệnh chạy hoặc duyệt đi qua hàm workflow và kiểm tra revision hiện hành. Snapshot tham chiếu đến các phiên bản dữ liệu bất biến. Tập đầu vào V1 được khóa riêng, còn snapshot rà soát hoặc xuất có thể được tạo lại sau bất kỳ quyết định mới nào.

### Task 1 — Tạo dự án và lưu hồ sơ trên Windows

**Files:** `pyproject.toml`, `src/slr_engine/core/types.py`, `src/slr_engine/core/store.py`, `src/slr_engine/ui/app.py`, `tests/test_project.py`.

**Interfaces:** `open_store(root: Path) -> Store`; `create_project(db: Store, title: str) -> ProjectId`; `list_projects(db: Store) -> list[ProjectSummary]`. `Store` cung cấp transaction, schema version và thư mục artifact theo project. Giao diện có danh sách dự án, nút tạo và trạng thái các bước.

- [ ] Viết `test_project_survives_restart`, kiểm `list_projects(reopened)[0].id == project_id` sau khi đóng kho. Viết `test_two_projects_have_separate_artifacts`, dùng tên dự án trùng trong đường dẫn Windows có dấu và khoảng trắng.
- [ ] Chạy `python -m pytest tests/test_project.py -q` và xác nhận ca đích thất bại trước triển khai.
- [ ] Hiện thực các interface trên với khóa ngoại SQLite, migration đầu tiên và thư mục theo ID. Gắn giao diện tạo/mở dự án vào `app.py`.
- [ ] Chạy lại lệnh test và mở ứng dụng bằng `python -m streamlit run src/slr_engine/ui/app.py --server.address 127.0.0.1`. Tạo dự án, tắt ứng dụng, mở lại và kiểm tra dữ liệu.
- [ ] Commit `feat: add local SLR project workspace`.

### Task 2 — Tác vụ có thể chạy tiếp và Ollama

**Files:** `src/slr_engine/core/jobs.py`, `src/slr_engine/core/worker.py`, `src/slr_engine/core/ollama.py`, `tests/test_worker.py`.

**Interfaces:** `enqueue(db: Store, spec: JobSpec) -> JobId`; `job_status(db: Store, job_id: JobId) -> JobStatus`; `run_next(db: Store, handlers: dict[str, JobHandler]) -> bool`. Handler nhận `(db: Store, job: JobSpec)` và trả `JobResult`. `OllamaClient.generate(request: ModelRequest) -> ModelResponse`.

- [ ] Viết `test_resume_after_result_persisted`, kiểm `count_results(job_id) == 1` khi worker khởi động lại sau lỗi tại ranh giới cập nhật tiến độ. Viết `test_timeout_and_invalid_output_are_visible`, kiểm timeout có retry giới hạn hai lần sau lần đầu và lỗi cuối còn log gốc. Dùng Ollama giả lập.
- [ ] Chạy `python -m pytest tests/test_worker.py -q`, xác nhận các ca thất bại.
- [ ] Dùng khóa idempotency từ tác vụ, đầu vào và phiên bản. Gắn quyền xử lý với lease có hạn, commit kết quả hợp lệ và trạng thái hoàn tất cùng transaction. Lưu hash đầu vào, protocol, prompt, model digest, đầu ra gốc, thời gian và lỗi. Cho giao diện đọc trạng thái qua `job_status`. Worker chạy riêng với phiên trình duyệt và giữ tối đa một yêu cầu inference đồng thời.
- [ ] Chạy lại lệnh test. Kiểm Ollama chỉ dùng loopback và tình trạng dịch vụ mất kết nối hiện rõ trong giao diện.
- [ ] Commit `feat: run resumable local research jobs`.

### Task 3 — Hướng dẫn lập và khóa protocol

**Files:** `src/slr_engine/workflow/protocol.py`, `src/slr_engine/profiles/swt302_w7.yaml`, `src/slr_engine/profiles/custom.yaml`, `src/slr_engine/ui/protocol.py`, `tests/test_protocol.py`.

**Interfaces:** `suggest_protocol(client: OllamaClient, topic_or_rq: str) -> ProtocolSuggestion`; `save_draft(db: Store, project_id: ProjectId, draft: ProtocolDraft) -> RevisionId`; `approve_protocol(db: Store, revision: RevisionId, actor: str) -> FrozenProtocol`; `require_frozen(db: Store, revision: RevisionId) -> FrozenProtocol`; `amend_protocol(db: Store, revision: RevisionId, draft: ProtocolDraft, actor: str, reason: str) -> RevisionId`.

- [ ] Viết `test_unapproved_protocol_is_rejected`, `test_amendment_keeps_frozen_revision` và `test_course_profile_preserves_course_rules`. Kiểm bản gốc giữ nguyên hash, lịch sử có người/lý do sửa, và phiên bản chưa duyệt không dùng để tìm chính thức.
- [ ] Chạy `python -m pytest tests/test_protocol.py -q`, xác nhận các ca thất bại.
- [ ] Hiện thực protocol gồm RQ/PICO, nguồn và truy vấn, khoảng thời gian, IC/EC và nhánh điều kiện, tiêu chí pilot, kiểm chéo, schema trích xuất, cổng và yêu cầu tổng hợp. Chụp phiên bản, người duyệt và hash khi khóa. Cho người dùng bắt đầu bằng đề tài hoặc RQ, xét gợi ý, điền và duyệt. Sửa đổi đánh dấu dữ liệu hạ nguồn cần xem lại theo revision và giữ snapshot cũ.
- [ ] Chạy lại lệnh test. Trong giao diện, tạo cả mẫu SWT302 và mẫu tùy chỉnh, khóa rồi sửa một tiêu chí và đối chiếu hai phiên bản.
- [ ] Commit `feat: guide and version review protocols`.

### Task 4 — Tìm kiếm, nhập và khử trùng

**Files:** `src/slr_engine/workflow/discovery.py`, `src/slr_engine/workflow/dedup.py`, `src/slr_engine/workflow/openalex.py`, `src/slr_engine/ui/discovery.py`, `tests/test_discovery.py`.

**Interfaces:** `start_search(db: Store, revision: RevisionId, request: SearchRequest) -> RunId`; `parse_import(blob: bytes, format: ImportFormat) -> list[SourceRecordInput]`; `import_records(db: Store, context: ImportContext, inputs: list[SourceRecordInput]) -> RunId`; `resolve_dedup(db: Store, decision: DedupDecision) -> PaperId`; `confirm_v1_input(db: Store, revision: RevisionId, runs: list[RunId]) -> SnapshotId`. `OpenAlexAdapter.search_page(request: SearchRequest, cursor: str | None) -> SourcePage` cung cấp từng trang có dữ liệu gốc và con trỏ.

- [ ] Viết `test_exact_duplicate_keeps_both_source_links`, `test_doi_with_conflicting_metadata_requires_review`, `test_partial_source_keeps_cursor_and_incomplete_status` và `test_csv_ris_bibtex_import`. Kiểm nguồn ngắt giữa chừng giữ bản ghi đã lưu và không có trạng thái hoàn tất. Kiểm thăm dò và tìm chính thức có phạm vi tách biệt.
- [ ] Chạy `python -m pytest tests/test_discovery.py -q`, xác nhận các ca thất bại.
- [ ] Gắn OpenAlex và parser nhập với worker. Lưu nguồn, thành viên nếu có, truy vấn gốc/thực thi, bộ lọc, ngày, số báo và nhận được, trang gốc và con trỏ. Chuẩn hóa DOI. Khi thiếu DOI, dùng tiêu đề chuẩn hóa, năm và tác giả. So khớp mờ hoặc DOI mâu thuẫn tạo đề mục duyệt. Ghi EC-D và mọi quan hệ giữa bản ghi gốc với paper sau gộp. Giao diện cho thấy nguồn lỗi, trạng thái khử trùng và thao tác chốt tập V1.
- [ ] Chạy lại lệnh test. Thử truy vấn có fixture phân trang và nhập dữ liệu có tiếng Việt. Kiểm số bài theo nguồn trước và sau khử trùng.
- [ ] Commit `feat: ingest and deduplicate evidence sources`.

### Task 5 — Pilot và duyệt V1 theo lô

**Files:** `src/slr_engine/workflow/screening.py`, `src/slr_engine/workflow/pilot.py`, `src/slr_engine/ui/v1.py`, `tests/test_v1.py`.

**Interfaces:** `evaluate_v1(protocol: FrozenProtocol, metadata: PaperMetadata, assessment: CriterionAssessment | None) -> V1Proposal`; `report_pilot(db: Store, pilot_run: RunId, reference: PilotReference) -> PilotReport`; `approve_pilot(db: Store, pilot_run: RunId, actor: str) -> None`; `start_v1(db: Store, input_id: SnapshotId, mode: V1Mode, model: ModelConfig) -> RunId`; `decide_v1(db: Store, run_id: RunId, actions: list[V1DecisionInput], actor: str) -> list[DecisionId]`.

- [ ] Viết `test_unknown_alternative_retains_candidate`, kiểm `proposal.label == "Unsure"` khi nhánh A không đạt và nhánh B chưa đủ dữ liệu. Viết `test_missing_abstract_skips_inference`, `test_invalid_quote_enters_manual_queue`, `test_batch_rejects_flagged_or_stale_record` và `test_full_run_requires_matching_passed_pilot`. Kiểm phiếu V1 cuối và đề xuất AI được lưu riêng.
- [ ] Chạy `python -m pytest tests/test_v1.py -q`, xác nhận các ca thất bại.
- [ ] Model trả kết quả có/không/chưa đủ thông tin và đoạn văn cho từng tiêu chí. Code đối chiếu trích dẫn, đánh giá quy tắc từng nhánh và tính nhãn. Hiển thị lý do và bằng chứng từng dòng, duyệt theo lô các đề xuất rõ, duyệt riêng ca gắn cờ. Gắn quyền mở lượt thật với kết quả pilot cùng protocol, model digest, prompt và cấu hình. Báo phân bố nhãn, bài bị loại nhầm, lỗi bằng chứng, recall nhóm đi V2 và tốc độ.
- [ ] Chạy lại lệnh test. Duyệt một lô và một ca sát ranh trong giao diện, xác nhận Include và Unsure vào danh sách V2.
- [ ] Commit `feat: pilot and approve title abstract screening`.

### Task 6 — Truy xuất PDF và quyết định V2

**Files:** `src/slr_engine/workflow/documents.py`, `src/slr_engine/workflow/v2.py`, `src/slr_engine/ui/v2.py`, `tests/test_v2.py`.

**Interfaces:** `resolve_open_pdf(metadata: PaperMetadata) -> OpenPdfCandidate | None`; `attach_pdf(db: Store, paper_id: PaperId, data: bytes, origin: DocumentOrigin) -> DocumentId`; `parse_pdf(db: Store, document_id: DocumentId) -> ParseResult`; `decide_v2(db: Store, paper_id: PaperId, revision: RevisionId, input: V2DecisionInput, actor: str) -> DecisionId`.

- [ ] Viết `test_pdf_pages_map_to_source`, `test_unavailable_is_distinct_from_excluded`, `test_parser_failure_preserves_pdf` và `test_v2_requires_per_paper_decision`. Kiểm đề xuất AI không thay đổi tập nhận cuối.
- [ ] Chạy `python -m pytest tests/test_v2.py -q`, xác nhận các ca thất bại.
- [ ] Gợi ý bản mở từ metadata, cho nhập PDF và lưu nguồn/quyền, hash và các trang. Ghi riêng chưa lấy được, lỗi đọc và PDF không có lớp chữ. Dùng protocol và bằng chứng có trang để gợi ý V2. Giao diện mở PDF ở nguồn, yêu cầu người dùng chốt từng bài và ghi lý do loại hoặc xác nhận không truy xuất được. Lưu near-RQ theo tiêu chí dự án.
- [ ] Chạy lại lệnh test. Thử PDF có chữ, PDF lỗi và paper chưa có PDF, đối chiếu trạng thái trong giao diện.
- [ ] Commit `feat: retrieve full text and approve V2 screening`.

### Task 7 — Mở rộng một lượt theo trích dẫn

**Files:** `src/slr_engine/workflow/snowball.py`, `src/slr_engine/workflow/openalex.py`, `src/slr_engine/ui/snowball.py`, `tests/test_snowball.py`.

**Interfaces:** `suggest_seeds(db: Store, revision: RevisionId) -> list[SeedCandidate]`; `approve_seed(db: Store, revision: RevisionId, paper_id: PaperId, actor: str) -> SeedId`; `start_snowball(db: Store, seed_id: SeedId, direction: CitationDirection, request: CitationRequest) -> RunId`; `OpenAlexAdapter.citation_page(request: CitationRequest, cursor: str | None) -> SourcePage`.

- [ ] Viết `test_seed_requires_approved_v2_include`, `test_both_directions_keep_provenance_without_double_count` và `test_new_record_must_pass_both_rounds`. Kiểm bản mẫu SWT302 chặn vòng thứ hai theo từng hướng và giữ lý do lọc khi seed vượt mốc trích dẫn.
- [ ] Chạy `python -m pytest tests/test_snowball.py -q`, xác nhận các ca thất bại.
- [ ] Áp quy tắc seed SWT302: một seed đã nhận ở V2 cho mỗi thành viên, khớp ít nhất 3/4 PICO, ưu tiên 10–200 trích dẫn. Phá hòa theo khớp I và O, trích dẫn/năm rồi năm. Trên 200 trích dẫn ghi bộ lọc từ khóa P/I. Tổ chức một lượt mỗi hướng qua kết nối hoặc file nhập, giữ hướng, seed DOI, số đã lướt, thêm và nhận cuối. Đưa bản ghi mới qua cùng dedup, V1/V2 và cùng protocol.
- [ ] Chạy lại lệnh test. Trên giao diện, duyệt seed, nhập danh sách một hướng và chạy hướng còn lại qua nguồn giả lập.
- [ ] Commit `feat: expand approved seeds by citations`.

### Task 8 — Bảng bằng chứng có vị trí nguồn

**Files:** `src/slr_engine/workflow/evidence.py`, `src/slr_engine/workflow/snapshot.py`, `src/slr_engine/ui/evidence.py`, `tests/test_evidence.py`.

**Interfaces:** `queue_extraction(db: Store, paper_id: PaperId, revision: RevisionId, model: ModelConfig) -> JobId`; `verify_locator(db: Store, locator: EvidenceLocator) -> LocatorStatus`; `decide_evidence(db: Store, action: EvidenceDecisionInput, actor: str) -> EvidenceId`; `approved_evidence(db: Store, snapshot: SnapshotId) -> list[EvidenceValue]`; `create_snapshot(db: Store, revision: RevisionId) -> SnapshotId`. Task 9 và 10 dùng cùng hàm snapshot này, bổ sung các bảng do từng task quản lý vào nội dung đóng băng.

- [ ] Viết `test_w7_template_has_ten_columns`, `test_metric_keeps_dataset_unit_and_comparator`, `test_unverified_quote_needs_review` và `test_replaced_pdf_marks_current_evidence_stale`. Kiểm snapshot cũ vẫn trỏ hash PDF gốc, bản hiện hành cần duyệt lại và giá trị N/A cần xác nhận.
- [ ] Chạy `python -m pytest tests/test_evidence.py -q`, xác nhận các ca thất bại.
- [ ] Trích xuất theo schema W7 hoặc các trường định kiểu trong protocol riêng. Mẫu W7 có Paper, Tool/LLM, Dataset, Metric, Đối chứng, Kết quả, Code, Hạn chế, Gần RQ và Tin cậy. Lưu locator gồm document ID/hash, trang và đoạn/bảng/hình, phân biệt dữ liệu thiếu và lỗi parser. Hiện đề xuất và bất đồng với nguồn, hỗ trợ sửa hoặc nhập có dẫn chứng thủ công. Critic đưa đề nghị vào hàng duyệt, còn giá trị đã duyệt chỉ thay đổi qua quyết định của người dùng. Tạo snapshot cố định phiên bản nguồn, quyết định và bằng chứng để dùng cho kiểm chéo và gói xuất.
- [ ] Chạy lại lệnh test. Duyệt một giá trị số và một hạn chế từ PDF, mở lại trang nguồn và kiểm nội dung.
- [ ] Commit `feat: review traceable evidence values`.

### Task 9 — Kiểm chéo độc lập và gộp SWT302

**Files:** `src/slr_engine/workflow/crosscheck.py`, `src/slr_engine/workflow/team_import.py`, `src/slr_engine/workflow/snapshot.py`, `src/slr_engine/ui/crosscheck.py`, `tests/test_crosscheck.py`.

**Interfaces:** `create_review_packet(db: Store, snapshot: SnapshotId, request: ReviewPacketRequest) -> ReviewPacket`; `import_review(db: Store, data: bytes) -> ReviewImportReport`; `import_contribution(db: Store, revision: RevisionId, bundle: ContributionBundle) -> ContributionImportReport`; `resolve_conflict(db: Store, input: ResolutionInput, actor: str) -> ResolutionId`.

- [ ] Viết `test_v1_packet_is_blind_and_sampling_repeatable`, `test_evidence_sample_for_two_checks_both`, `test_stale_review_packet_does_not_override_decision` và `test_two_contribution_bundles_keep_lineage_and_detect_conflict`. Kiểm sai revision bị chặn, bản nhập lại giữ một phần đóng góp, và bất đồng có cả hai giá trị.
- [ ] Chạy `python -m pytest tests/test_crosscheck.py -q`, xác nhận các ca thất bại.
- [ ] Phiếu V1 mang mã, tiêu đề, abstract và thông tin cần xét, bỏ nhãn, lý do và dự đoán ban đầu. Dùng seed lưu lại. Mẫu SWT302 hỗ trợ hiệu chỉnh trích xuất 2–3 paper trước khi chạy hàng loạt. Kiểm chéo bảng theo tỷ lệ và ưu tiên paper khớp ít nhất 3 yếu tố PICO. Báo số mục, số ô, bất đồng, tỷ lệ, người kiểm và phân xử. Khi tỷ lệ ô lệch trên 10%, ghi yêu cầu rà lại bảng trích xuất. Gói thành viên có phiên bản, provenance, quyết định, bảng và locator, nhập theo transaction và phát hiện trùng/xung đột qua dedup. Cung cấp nhập/xuất mẫu qua trình duyệt và đưa kết quả kiểm vào snapshot.
- [ ] Chạy lại lệnh test. Xác nhận hai phiếu cùng seed cho cùng tập, ghi rõ cách xử lý mẫu nhỏ. Nhập thử hai gói đóng góp qua giao diện.
- [ ] Commit `feat: import blind reviews and course contributions`.

### Task 10 — Tổng hợp theo RQ, PRISMA và gói xuất

**Files:** `src/slr_engine/workflow/synthesis.py`, `src/slr_engine/workflow/reporting.py`, `src/slr_engine/workflow/snapshot.py`, `src/slr_engine/ui/reports.py`, `src/slr_engine/profiles/swt302_exports/`, `tests/test_reports.py`.

**Interfaces:** Tiêu thụ `create_snapshot(db: Store, revision: RevisionId) -> SnapshotId` từ Task 8. Cung cấp `check_readiness(db: Store, snapshot: SnapshotId) -> ReadinessReport`; `compute_prisma(db: Store, snapshot: SnapshotId) -> PrismaCounts`; `suggest_synthesis(db: Store, snapshot: SnapshotId, model: ModelConfig) -> JobId`; `decide_claim(db: Store, input: ClaimDecisionInput, actor: str) -> ClaimId`; `export_package(db: Store, snapshot: SnapshotId, kind: ExportKind, target: Path) -> ExportManifest`.

- [ ] Viết `test_prisma_agrees_with_csv_across_branches_and_members`, `test_w7_gates_on_reviewed_merged_evidence`, `test_official_export_requires_resolved_conflicts_and_required_checks`, `test_claim_must_cite_current_approved_evidence` và `test_snapshot_reexport_repeats_counts_and_values`. Kiểm ít nhất một tình huống P1 có 11 bài và một tình huống 12 bài. Kiểm draft chỉ rõ nguyên nhân chưa đạt, paper không truy xuất được có số riêng và file mặc định không chứa PDF.
- [ ] Chạy `python -m pytest tests/test_reports.py -q`, xác nhận các ca thất bại.
- [ ] Tính số từ snapshot bất biến, giữ phễu chính, nhánh trích dẫn và số gộp/khử trùng. Đối chiếu tên cột và công thức SWT302 gốc bằng fixture. P1–P5 của W7 kiểm từ bảng gộp đã duyệt với 12 bài trở lên, Tool/LLM đạt 90%, kết quả số đạt 50%, hạn chế đạt 50% và metric cụ thể. Ghi rõ tử số, mẫu số và lý do. Tạo tổng hợp theo từng RQ, dẫn bằng chứng ủng hộ và trái chiều, hiện hạn chế và phạm vi tìm. Đưa truy vấn phản chứng qua Task 4 và xử lý ứng viên bổ sung qua các vòng trước khi dùng làm bằng chứng. Xuất protocol, search log, CSV 01/02/03, PRISMA, evidence table, cross-check, quality, bản đồ/RQ và manifest.
- [ ] Gắn vào mẫu SWT302 bản đồ PICO, danh sách ứng viên phản chứng từ 3/4 yếu tố, phân loại GAP-T/M/D/C và tính khả thi. Khi báo gap mạnh, kiểm bằng chứng phản bác, đếm các nhóm tác giả độc lập và ghi mẫu số như tài liệu W7. Đưa nhận định đã duyệt và các dẫn chứng tương ứng vào snapshot xuất.
- [ ] Chạy lại lệnh test và `python -m pytest -q`. Xuất bản nháp và bản chính thức từ hai snapshot kiểm thử, đối soát từng số đếm và thử mở nguồn của một nhận định.
- [ ] Commit `feat: synthesize findings and export reproducible SLR packages`.

### Task 11 — Nghiệm thu Windows và chuẩn bị GitHub Release

**Files:** `scripts/setup.ps1`, `scripts/start.ps1`, `scripts/package.ps1`, `.github/workflows/windows.yml`, `tests/test_workflow.py`, `docs/windows-install.md`, `docs/acceptance/slr-mvp.md`, `README.md`.

**Interfaces:** `setup.ps1` chuẩn bị môi trường và báo dependency thiếu. `start.ps1` khởi động worker và giao diện loopback. `package.ps1 -Version <version>` tạo gói Windows và checksum. Biên bản ghi dữ liệu, protocol và model/prompt, máy chạy, thời gian, dung lượng/tài nguyên, bằng chứng từng tiêu chí và trạng thái đạt/chưa đạt.

- [ ] Thêm `test_complete_workflow_draft_and_official` chạy fixture biết trước kết quả, bao phủ đủ tám module. Kiểm nháp khi protocol còn thiếu điều kiện và chính thức sau phân xử. Thêm `test_resume_and_export_stable_snapshot` và ca hàng đợi khoảng 17.000 bản ghi với model giả lập. Chạy `python -m pytest tests/test_workflow.py -q`.
- [ ] Viết script đóng gói ZIP, chỉ đạo GitHub Actions chạy test trên Windows và giữ gói kèm checksum dưới dạng artifact. Hướng dẫn cài, cấu hình Ollama local, chạy, backup/restore và nâng cấp. Chạy `powershell -NoProfile -File scripts/package.ps1 -Version 0.1.0-rc.1` rồi thử từ thư mục mới có dấu và khoảng trắng. Kiểm dừng/mở lại worker và phục hồi dữ liệu từ backup.
- [ ] Trên Windows đích, dùng truy vấn OpenAlex nhỏ đã duyệt, một nguồn nhập thêm, đủ dữ liệu để đi qua toàn bộ luồng, và lát cắt Museum Paper 1. Dùng khoảng 40 bản ghi hiệu chỉnh, 60 bản ghi đánh giá giữ riêng và 5–10 PDF thật. Trước lượt đo, xác nhận nhãn tham chiếu. Chạy riêng các ca ALCE, ARTEMIS, EVisRAG và FBV-KGQA. Báo số ca giữ/loại, lỗi loại nhầm và recall giữ cho V2. Tiêu chí đề xuất của pilot Museum là giữ toàn bộ ca tham chiếu cần V2 trong tập đánh giá. Kết quả không mở lượt toàn bộ nếu pilot chưa đạt.
- [ ] So thời gian người dùng làm V1 và trích xuất thủ công với quy trình có ứng dụng trên hai tập tương đương. Ghi thời gian máy riêng, mục tiêu giảm ít nhất 25% tổng thời gian thao tác của hai bước, số bài/giờ, RAM và ước lượng quy mô lớn từ số đo. Báo giới hạn mẫu và ca lỗi. Khi chưa đạt, ghi đúng tiêu chí chưa đạt và tái đo sau hiệu chỉnh. Nghiệm thu 17.000 bản ghi kiểm khả năng nhập và quản lý hàng đợi, không dùng làm tuyên bố đã suy luận đủ 16.609 bản ghi thật.
- [ ] Đối chiếu biên bản với các kịch bản trong đặc tả, chạy `python -m pytest -q` và xác nhận GitHub Actions Windows xanh. Commit `release: prepare Windows SLR MVP and acceptance report`.
- [ ] Khi người dùng đồng ý phát hành và đủ điều kiện nghiệm thu, đưa gói đã kiểm cùng checksum, hướng dẫn và ghi chú giới hạn lên GitHub Releases. Tải lại artifact của release, so checksum và mở thử từ gói đó trên Windows.
