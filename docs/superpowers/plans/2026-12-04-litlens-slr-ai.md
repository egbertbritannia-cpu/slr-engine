# Kế hoạch triển khai AI cho LitLens và SLR Engine

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Từ câu hỏi nghiên cứu, một người có thể thu thập bài, duyệt sàng lọc, đối chiếu bằng chứng và xuất kết quả AI có thể kiểm chứng trên giao diện Classic.

**Architecture:** SLR Engine giữ SQLite, worker, trạng thái duyệt và snapshot chính thức. Chuyển các khả năng tìm bài và lấy PDF cần cho luồng AI từ LitLens qua adapter vào cùng kho bài. Active learning sắp bài ở V1. Tìm kiếm kết hợp và reranking sắp đoạn văn cho RAG. GraphRAG bổ sung bằng chứng qua các quan hệ đã được duyệt.

**Tech Stack:** Python 3.11+, SQLite, Ollama qua HTTP, PyMuPDF, Streamlit, pytest và Playwright Chromium. Lựa chọn kỹ thuật đề xuất cho bản cá nhân gồm FTS5/BM25, cosine trên embedding cục bộ, bộ phân loại logistic cho V1 và Ollama chấm mức liên quan cho reranking.

**Spec:** [Thiết kế AI đã duyệt](../specs/2026-12-04-litlens-slr-ai-design.md) · [Quy trình SLR nền](../specs/2026-12-04-slr-engine-mvp-design.md) · [Giao diện Classic](../specs/2026-12-04-classic-mac-slr-interface-design.md).

## Global Constraints

- Một người nghiên cứu trên Windows. Dùng lại màn hình Classic và worker hiện có. Các adapter thu thập và PDF ghi thẳng vào dự án, giữ ID chuẩn khi khử trùng.
- V1 duyệt theo lô, V2 duyệt từng bài. Người dùng có thể dừng sau mỗi giai đoạn, kiểm tra, sửa và tiếp tục. Mỗi đề xuất AI lưu phiên bản mô hình, prompt, protocol và đầu vào dùng để tạo nó.
- Đồ thị chính thức chỉ dùng bài hiện được duyệt giữ ở V2. Người dùng duyệt từng quan hệ. Nhận định trong gói chính thức truy được về bằng chứng đã duyệt.
- Dữ liệu tổng hợp dùng để nghiệm thu chức năng. Đánh giá chất lượng thật dùng tập tham chiếu tách khỏi huấn luyện, ngưỡng được ghi trong protocol trước lượt đo.
- Phạm vi tài liệu là bảy năng lực AI và phần nối LitLens cần cho chúng. Các bước đóng gói, cài và chạy thử nhắm tới máy Windows cá nhân.

## Review Focus

1. Worker dừng giữa lúc đã ghi kết quả và chưa kết thúc job. Khi mở lại phải còn một kết quả, đúng trạng thái duyệt (T1).
2. PDF thay đổi hoặc trang được chép lại thủ công. Người dùng vẫn xem được nguồn của nhận định cũ, lượt mới truy xuất đúng văn bản mới (T3, T6).
3. V1 chỉ có nhãn một lớp, có bài trùng hoặc người dùng sửa nhãn. Hàng chờ đầy đủ và nhãn holdout được cách ly (T2, T5).
4. Sai dự án, đổi quyết định V2 hoặc thu hồi duyệt một quan hệ. Đồ thị và lượt xuất mới phải loại căn cứ hết hiệu lực (T7).
5. Tập đánh giá thiếu nhãn, không có bài phù hợp hoặc có một câu chưa được thẩm định. Chỉ số thiếu mẫu số và chất lượng chưa đo hiện rõ trong báo cáo (T2, T8).

---

## Điểm xuất phát và cách chạy kế hoạch

Thư mục thực hiện là worktree `D:\project\slr-engine\.venv\worktrees\slr-test-tooling`. Đường dẫn mã bên dưới tính từ worktree. Mã tham chiếu LitLens nằm ở `D:\project\slr-engine\LitLens\slr\app\services`. Khi chuyển adapter, port phần client thuần và test tương ứng vào SLR Engine để bản cài chạy độc lập. Bản nguồn đã có worker, SQLite schema 18, pilot V1, đề xuất theo trang, critic, tổng hợp và nghiệm thu tổng hợp. Các kết quả cũ chỉ là mốc so sánh cho lần thực thi mới.

Chạy PowerShell từ worktree với thiết lập sau. Lượt chạy chuẩn đầu tiên ghi lại số test đạt/lỗi của mã trước thay đổi. Mọi lệnh pytest bên dưới dùng cùng thiết lập.

```powershell
$slrPython = "D:\project\slr-engine\.venv\Scripts\python.exe"
$env:PYTHONPATH = (Resolve-Path src).Path
$env:PLAYWRIGHT_BROWSERS_PATH = "D:\project\slr-engine\.venv\playwright-browsers"
& $slrPython -m pytest -q
```

Bản đồ tệp nằm ở đầu từng task. Ký hiệu `W/` là `src/slr_engine/workflow/`, `C/` là `src/slr_engine/core/`, `U/` là `src/slr_engine/ui/`. Các tệp khai báo mới phải được tạo ở task sở hữu. Với tệp đang có thay đổi, stage đúng phần vừa làm. Ghi nhận từng commit cục bộ sau khi các test liên quan đạt.

Thứ tự thực thi T1 → T9. Có thể nghiệm thu riêng T1–T2 (tác vụ và dữ liệu đo), T3–T5 (tìm đoạn và ưu tiên đọc), T6–T7 (bằng chứng và đồ thị), T8–T9 (báo cáo và bản cài). Mốc dừng của người dùng trong ứng dụng áp dụng cho từng giai đoạn SLR, độc lập với các mốc phát triển này.

### T1. Gắn sáu vai trò vào worker và lưu căn cứ của đề xuất

**Tệp** — Tạo `W/agent_runs.py`. Sửa `C/store.py`, `C/worker.py`, `W/{protocol,discovery,automation,v2,extraction,critic,synthesis,stages}.py`, `U/{app,panels}.py`. Test: `tests/integration/test_ai_roles.py`.

**Giao tiếp** — Dùng `enqueue`, các handler sẵn có và `record_review`. Cung cấp `agent_result(db, job_key: str) -> dict` với role, project_id, protocol_id, input_ref, model_digest, prompt_hash, runtime, source_refs, output, status. Tác vụ thu thập xác định ghi adapter/version. Tư vấn protocol trước khi có revision lưu ID bản nháp cùng hash đầu vào.

- [ ] Viết `test_resume_has_one_reviewable_result` với dữ liệu cố định. Kiểm tra cốt lõi: `assert len(results_for_job) == 1; assert resumed['status'] == 'reviewing'; assert next_stage_jobs == []`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_roles.py::test_resume_has_one_reviewable_result -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Nối các vai trò protocol, tìm bài, sàng lọc (V1/V2), trích xuất, phản biện và tổng hợp vào đúng entry point. Bổ sung migration từ schema 18, tăng và kiểm tra user_version ở cả hai đầu. Lưu kết quả với khóa theo lượt và đơn vị công việc. Ghi xong mới xác nhận job. Payload lỗi được lưu cùng lý do để duyệt. Hiển thị lịch sử cho dự án cũ kể cả khi thiếu thông tin phiên bản.
- [ ] Chạy lại sau khi dừng worker tại điểm đã ghi kết quả, thử JSON lỗi, sửa đầu vào và mở DB schema 18 hai lần. Kiểm tra sáu vai trò từ luồng ứng dụng, duyệt hiện hành trước khi lịch chạy tạo tác vụ cho giai đoạn kế tiếp. Chạy `& $slrPython -m pytest tests/integration/test_ai_roles.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: add reviewable AI role runs`.

### T2. Khóa tập tham chiếu và tiêu chí đo theo protocol

**Tệp** — Tạo `W/evaluation_sets.py`, `tests/fixtures/slr/ai/references.json`. Sửa `C/store.py`, `W/protocol.py`, `U/app.py`. Test: `tests/integration/test_ai_eval_sets.py`.

**Giao tiếp** — Dùng ID bài chuẩn, revision và pilot hiện có. Cung cấp `freeze_eval_set(db, project_id: str, revision: str, manifest: dict) -> str` và `holdout_paper_ids(db, project_id: str, revision: str) -> set[str]`.

- [ ] Viết `test_split_rejects_alias_leakage` với dữ liệu cố định. Kiểm tra cốt lõi: `with pytest.raises(ValueError, match='holdout'): freeze_eval_set(db, project_id, revision, overlapping_manifest)`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_eval_sets.py::test_split_rejects_alias_leakage -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Khi khóa protocol, đóng băng K, ngân sách đọc và ngưỡng đạt của từng chỉ số. Sau khi có bài và trước lượt đo, khóa hash cùng danh sách ID của tập tham chiếu. mọi báo cáo giữ cả hai phiên bản. Manifest có loại synthetic/real, split, ID chuẩn theo bài, câu hỏi, đoạn và đáp án trích xuất/nhận định. Cả đoạn của PDF và bí danh DOI đi cùng bài. Cho phép lưu bộ đang gán nhãn dưới dạng nháp. Chuẩn hóa mọi ID trước khi kiểm giao nhau. Protocol cũ mở được và giữ các quy tắc pilot cũ.
- [ ] Thử trùng alias và trùng bài giữa hai split, đổi nhãn sau khi khóa tạo phiên bản riêng. Kiểm protocol thiếu ngưỡng chỉ cho báo cáo thăm dò và không cho tuyên bố đạt. Chạy `& $slrPython -m pytest tests/integration/test_ai_eval_sets.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: freeze evaluation references and thresholds`.

### T3a. Thu thập bài và lấy PDF mở vào thư viện chung

**Tệp** — Tạo `W/source_adapters.py`. Sửa `W/{discovery,documents}.py`, `C/worker.py`, `U/{app,panels}.py`. Tham chiếu `semantic_scholar.py`, `pdf_downloader.py` của LitLens. Test: `tests/integration/test_ai_acquisition.py`.

**Giao tiếp** — Giữ `start_openalex_search`, `import_records` và `attach_pdf`. Thêm `start_source_search(db, project_id: str, revision: str, source: str, query: str) -> str` trả batch ID và `resolve_oa_candidates(db, project_id: str, paper_id: str) -> list[str]` trả URL PDF mở đã xác định.

- [ ] Viết `test_two_sources_one_paper_with_oa_fallback` với dữ liệu cố định. Kiểm tra cốt lõi: `assert acquired_paper_count == 1; assert len(source_records) == 2; assert document_origin == 'unpaywall'`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_acquisition.py::test_two_sources_one_paper_with_oa_fallback -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Đưa adapter Semantic Scholar phân trang vào cùng kho với OpenAlex. Khi metadata thiếu PDF mở hoặc URL chính lỗi, thử ứng viên tiếp theo và tra DOI ở Unpaywall. Lưu nguồn, cursor, URL, lý do tiếp cận và lỗi từng lần. Tách HTTP transport để test offline. Màn hình nguồn và toàn văn hiển thị tiến độ, lỗi và hành động thử lại trên đúng bài.
- [ ] Mô phỏng 429, retry cùng trang, DOI trùng, nguồn chính lỗi, DOI thiếu, toàn bộ nguồn hết ứng viên. Xác nhận bản gốc và số đếm theo nguồn đúng, một PDF hợp lệ đi thẳng vào thư viện. Chạy `& $slrPython -m pytest tests/integration/test_ai_acquisition.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: acquire papers and open PDFs in the review workflow`.

### T3b. Lập chỉ mục PDF và truy xuất theo từ khóa và theo nghĩa

**Tệp** — Tạo `W/retrieval.py`. Sửa `C/store.py`, `C/worker.py`, `W/documents.py`, `U/panels.py`. Test: `tests/integration/test_ai_retrieval.py`.

**Giao tiếp** — Dùng `attach_pdf`, `transcribe_page`. Cung cấp `index_document(db, project_id: str, document_id: str, embed_model: str) -> int`, `hybrid_search(db, project_id: str, revision: str, rq: str, k: int, *, allowed_ids: set[str] | None = None) -> list[str]` trả ID đoạn theo thứ tự, và `read_passage(db, project_id: str, passage_id: str) -> dict` trả paper_id, document_id, text_hash, page (từ 1), start, end, text.

- [ ] Viết `test_find_exact_and_paraphrased_passages` với dữ liệu cố định. Kiểm tra cốt lõi: `assert exact_passage in exact_hits[:k]; assert gold_paraphrase in semantic_hits[:k]`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_retrieval.py::test_find_exact_and_paraphrased_passages -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Đọc văn bản trang từ DB, kể cả bản chép đã duyệt. Cắt đoạn theo trang, theo cửa sổ 1.200 ký tự chồng 150 ký tự. Khóa đoạn theo phiên bản văn bản và vị trí. Index FTS5 cho từ khóa, embedding Ollama theo lô cho cosine. Kết hợp hai danh sách bằng tổng 1/(60 + hạng), phá hòa theo ID. Khóa cache gồm hash đoạn và digest mô hình. Khi thiếu mô hình hoặc FTS5, hiển thị rõ chế độ đang dùng. Áp dụng allowed_ids trước khi cắt top K ở cả hai nhánh.
- [ ] Thử PDF quét, đổi bản PDF, sửa bản chép trang, cách ly dự án và đổi embedding. Đo recall@K trên đoạn đúng với cùng tập truy vấn. Kết quả cũ giữ ID mở được. Chạy `& $slrPython -m pytest tests/integration/test_ai_retrieval.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: index traceable passages for hybrid search`.

### T4. Xếp hạng lại các đoạn trước khi cấp cho RAG

**Tệp** — Tạo `W/reranking.py`. Sửa `C/store.py`, `tests/support/fake_services.py`. Test: `tests/integration/test_ai_reranking.py`.

**Giao tiếp** — Nhận ID từ `hybrid_search` và nội dung từ `read_passage`. Cung cấp `rerank(db, project_id: str, rq: str, passage_ids: list[str], model: str) -> list[str]`.

- [ ] Viết `test_rerank_preserves_candidates` với dữ liệu cố định. Kiểm tra cốt lõi: `assert set(after) == set(before); assert len(after) == len(before); assert after.index(gold) < before.index(gold)`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_reranking.py::test_rerank_preserves_candidates -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Chấm từng cặp câu hỏi–đoạn bằng Ollama với schema điểm nguyên 0–3, tùy chọn suy luận cố định, cache theo query, nội dung, phiên bản prompt và mô hình. Phá hòa theo hạng ban đầu. Lưu cả hai thứ tự. Khi timeout hoặc điểm sai schema, dùng thứ tự truy xuất ban đầu cho lượt đó và ghi lý do.
- [ ] Chạy với điểm giả cố định, danh sách rỗng, đồng điểm và timeout. Mức cải thiện trên dữ liệu thật được đo ở T8. Chạy `& $slrPython -m pytest tests/integration/test_ai_reranking.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: rerank retrieved evidence passages`.

### T5. Ưu tiên hàng chờ V1 từ các quyết định đã duyệt

**Tệp** — Tạo `W/active_learning.py`. Sửa `W/automation.py`, `U/panels.py`, `pyproject.toml`, `requirements.lock`. Test: `tests/integration/test_ai_active_learning.py`.

**Giao tiếp** — Dùng `holdout_paper_ids`, input V1 đã đóng băng và quyết định hiện hành. Cung cấp `prioritize_v1(db, run_id: str) -> list[str]`, trả toàn bộ ID đang chờ, mỗi ID một lần.

- [ ] Viết `test_queue_changes_without_losing_unread_papers` với dữ liệu cố định. Kiểm tra cốt lõi: `assert set(after) == set(unread_ids); assert len(after) == len(unread_ids); assert gold_unread in after[:budget]; assert training_ids.isdisjoint(holdout)`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_active_learning.py::test_queue_changes_without_losing_unread_papers -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Dùng TF-IDF tiêu đề và abstract cùng logistic regression từ scikit-learn, khóa phiên bản tương thích Python 3.11 trong lock. Bắt đầu khi có ít nhất một nhãn INCLUDE và một EXCLUDE đã duyệt ở V1. Trước đó giữ thứ tự gốc. Sắp xác suất INCLUDE giảm dần, phá hòa bằng thứ tự gốc. Bỏ Unsure và nhãn AI khỏi tập học. Tính lại sau duyệt lô hoặc sửa quyết định, ghi phiên bản nhãn, seed và thứ tự hiển thị.
- [ ] So với thứ tự gốc sau cùng ngân sách đọc trên fixture, kiểm tra nhãn một lớp, thiếu abstract, alias, sửa nhãn, tải lại ứng dụng và không ghi quyết định V2. Dùng replay tập riêng ở T8. Chạy `& $slrPython -m pytest tests/integration/test_ai_active_learning.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: prioritize the V1 review queue`.

### T6. Tạo nhận định RAG có thể mở đúng bài, trang và đoạn

**Tệp** — Tạo `W/rag.py`. Sửa `W/{synthesis,snapshot}.py`, `C/worker.py`, `U/panels.py`. Test: `tests/integration/test_ai_rag.py`.

**Giao tiếp** — Dùng `hybrid_search`, `rerank`, `read_passage` và `validate_evidence`. Cung cấp `draft_answer(db, snapshot_id: str, rq: str, model: str, k: int) -> dict` trả status, claims, citations và trace_id. Mỗi citation có passage_id, evidence_id và quote.

- [ ] Viết `test_claim_links_to_snapshot_evidence` với dữ liệu cố định. Kiểm tra cốt lõi: `assert citation['quote'] in cited_page_text; assert citation['evidence_id'] in approved_evidence; assert unsupported['status'] == 'insufficient_evidence'`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_rag.py::test_claim_links_to_snapshot_evidence -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Lọc theo tập bài và bằng chứng hợp lệ của snapshot trước khi chọn top K. Giới hạn ngữ cảnh theo cấu hình mô hình và lưu danh sách đoạn thực gửi. Kiểm từng ID và trích dẫn nguyên văn trong đoạn tương ứng. Lưu nháp cùng phiên bản của nguồn. Chỉ đưa vào `save_claim` qua thao tác duyệt hiện có. Thêm hành động mở đúng trang, tô đoạn và hiện nguồn từ dòng nhận định trong giao diện.
- [ ] Thử ID bịa, đoạn đúng nhưng sai bài, nhận định thiếu căn cứ, đoạn ngoài snapshot, PDF đã thay và chữ có dấu. Link của nhận định cũ vẫn mở đúng phiên bản. Chạy `& $slrPython -m pytest tests/integration/test_ai_rag.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: ground synthesis drafts in cited evidence`.

### T7. Đưa quan hệ đã duyệt vào truy xuất GraphRAG

**Tệp** — Tạo `W/evidence_graph.py`. Sửa `C/store.py`, `C/worker.py`, `W/{rag,snapshot,exporting}.py`, `U/panels.py`. Test: `tests/integration/test_ai_graph.py`.

**Giao tiếp** — Dùng `current_v2`, `read_passage` và snapshot đã duyệt. Cung cấp `propose_edges(db, snapshot_id: str, model: str) -> list[str]`, `review_edge(db, edge_id: str, decision: str, reviewer: str) -> str`, `graph_context(db, snapshot_id: str, seed_passages: list[str]) -> list[str]`.

- [ ] Viết `test_only_approved_current_edges_expand_context` với dữ liệu cố định. Kiểm tra cốt lõi: `assert pending_target not in initial_context; assert approved_target in reviewed_context; assert revoked_target not in new_snapshot_context`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_graph.py::test_only_approved_current_edges_expand_context -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Lưu bảng quan hệ SQLite nối hai bằng chứng có nguồn, loại quan hệ (ủng hộ, mâu thuẫn, cùng phương pháp), hai đoạn dẫn, phiên bản và lịch sử duyệt. AI chỉ tạo đề xuất. UI hiện hai nguồn cạnh nhau để duyệt/sửa/từ chối từng quan hệ. Mở rộng một bước từ đoạn truy xuất, gộp đoạn trùng, xếp lại tập ứng viên rồi mới tạo nháp. Ghi ID các quan hệ thực dùng vào trace và gói xuất.
- [ ] Thử hai dự án có tên bài giống nhau, sửa V2 thành EXCLUDE, thu hồi quan hệ, đổi phiên bản bằng chứng, đồ thị rỗng và chạy lại job. Snapshot mới loại quan hệ hết hiệu lực, bản cũ giữ lịch sử. Chạy `& $slrPython -m pytest tests/integration/test_ai_graph.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: add reviewed evidence graph retrieval`.

### T8. Đánh giá từng giai đoạn với đường cơ sở và ví dụ sai

**Tệp** — Tạo `W/ai_evaluation.py`. Sửa `W/{automation,quality,snapshot,exporting}.py`, `U/panels.py`. Test: `tests/integration/test_ai_evaluation.py`.

**Giao tiếp** — Dùng tập đã khóa ở T2, pilot_report, trace của T3–T7. Cung cấp `evaluate_ai(db, snapshot_id: str, eval_set_id: str) -> dict` với metrics, denominators, baseline, examples, versions, dataset_kind và verdict.

- [ ] Viết `test_report_distinguishes_failed_unmeasured_and_passed` với dữ liệu cố định. Kiểm tra cốt lõi: `assert report['metrics']['recall_at_k'] == 0.5; assert empty['metrics']['retain_recall'] is None; assert empty['verdict'] == 'unmeasured'`.
- [ ] Chạy `& $slrPython -m pytest tests/integration/test_ai_evaluation.py::test_report_distinguishes_failed_unmeasured_and_passed -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Đối chiếu recall/precision V1 và số loại nhầm của pilot. Replay active learning theo ngân sách đọc cố định và cùng tập khởi tạo. Trong replay chỉ tiết lộ nhãn của bài đã đọc cho bản mô phỏng, giữ nguyên mô hình vận hành và nhãn của tập đánh giá cuối. Đo recall@K trước/sau hợp nhất, reciprocal rank trung bình trước/sau reranking, số ô trích xuất đúng trên số ô có đáp án, và tỷ lệ nhận định được người duyệt xác nhận có đủ căn cứ. Thêm màn hình bảng chấm ở U/panels.py để ghi assessment của người duyệt trên từng nhận định và phiên bản đoạn dẫn. Báo riêng thiếu nhãn, lỗi đầu ra và mẫu số. So ngưỡng của protocol. lưu CSV/JSON trong snapshot xuất.
- [ ] Chạy fixture có hai đoạn tham chiếu với một đoạn lọt top K, một câu chưa chấm và mẫu số 0. Kiểm bước chấm thủ công nhận định, lặp lại cùng seed, báo nguồn synthetic/real và liệt kê ví dụ sai theo RQ. Chỉ báo đạt chất lượng thật khi có holdout thật đủ nhãn, ngưỡng và kết quả đạt. Chạy `& $slrPython -m pytest tests/integration/test_ai_evaluation.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `feat: report stage-level AI evaluation`.

### T9. Nghiệm thu từ giao diện Classic đến gói chạy Windows

**Tệp** — Tạo `tests/e2e/test_classic_ai_workflow.py`, `docs/testing/ai-acceptance.md`. Sửa `U/{app,panels}.py`, `scripts/{setup,package}.ps1`, `docs/windows-install.md` để nối những hành động còn thiếu và hướng dẫn mô hình sinh/embedding. Test: `tests/e2e/test_classic_ai_workflow.py`.

**Giao tiếp** — Dùng các luồng và API T1–T8. Đầu ra là gói ZIP cài được trên Windows, hồ sơ chạy thử và bảng trạng thái từng cổng.

- [ ] Viết `test_resume_review_and_export_with_sources` với dữ liệu cố định. Kiểm tra cốt lõi: `assert exported_claim['citations']; assert exported_claim['edge_ids'] == [approved_edge_id]; assert report['dataset_kind'] == 'synthetic'`.
- [ ] Chạy `& $slrPython -m pytest tests/e2e/test_classic_ai_workflow.py::test_resume_review_and_export_with_sources -q`. Test mới phải thất bại ở hành vi đang thiếu.
- [ ] Lái trình duyệt từ đề tài đến truy vấn, nhận bài/PDF qua dịch vụ giả, duyệt pilot/V1, duyệt từng bài V2, trích xuất, mở PDF đúng trang, duyệt từng quan hệ, đọc nhận định và xuất snapshot. Đóng UI và worker ở mốc chờ rồi mở lại cùng data dir. Tại mỗi giai đoạn, kiểm số việc chờ và hành động tiếp tục. Hướng dẫn cài, chọn và kiểm tra hai loại mô hình trong gói Windows.
- [ ] Chạy toàn bộ pytest offline, đóng ZIP bằng scripts/package.ps1 -Version 0.1.0-ai.1 (chọn số mới nếu đã tồn tại), giải nén sang thư mục sạch và chạy setup/start. Kiểm tra Ollama thật trả embedding và câu trả lời dẫn đúng đoạn của PDF tổng hợp. Nếu thiếu runtime/model, ghi điểm bị chặn riêng. Lưu bản ghi nghiệm thu chức năng và trạng thái chất lượng thật. Chạy `& $slrPython -m pytest tests/e2e/test_classic_ai_workflow.py -q`, yêu cầu toàn bộ ca trong tệp đạt.
- [ ] Rà diff và commit phần của task với thông điệp `test: verify classic AI workflow and Windows package`.

## Tiêu chí bàn giao

| Mốc | Bằng chứng người nghiên cứu kiểm tra |
|---|---|
| T1–T2 | Mở lại một lượt đang chờ. Xem được nguồn, phiên bản, kết quả và tập tham chiếu đã khóa. |
| T3a–T5 | Tìm được một bài và PDF từ giao diện. Với một câu hỏi, so vị trí đoạn có căn cứ trước và sau reranking. Với V1, xem thứ tự bài đổi sau khi duyệt nhãn. |
| T6–T7 | Từ nhận định mở đúng đoạn gốc. Duyệt một quan hệ và quan sát nó xuất hiện trong ngữ cảnh của lượt GraphRAG mới. |
| T8–T9 | Báo cáo phân biệt kết quả tổng hợp và chất lượng trên dữ liệu thật. Bản cài chạy độc lập với checkout LitLens và mở lại đúng giai đoạn sau khi dừng. |

Chốt hai trạng thái riêng trong biên bản: **chức năng trên dữ liệu tổng hợp** và **chất lượng nghiên cứu trên dữ liệu thật**. Tại thời điểm lập kế hoạch, người dùng chưa có tập bài thật gán nhãn. Mốc thứ hai chờ bộ tham chiếu phù hợp.
