# SLR Multi-Agent Framework — Kiến trúc và kế hoạch triển khai

> **Tên dự án đề xuất:** `slr-ollama-harness`  
> **Định hướng:** Protocol-driven, local-first, human-in-the-loop, evidence-grounded, reproducible.  
> **Phạm vi:** Tự động hóa SLR (Systematic Literature Review), ưu tiên các sản phẩm RBL-1, RBL-2 và hỗ trợ RBL-3 của SWT302 (W6–W7).  
> **Chi phí mục tiêu:** 0 USD cho API LLM; tận dụng phần cứng sẵn có và nguồn tài liệu miễn phí.  
> **Trạng thái:** Tài liệu thiết kế đề xuất, chưa phải hệ thống đã được triển khai hay benchmark.

## Mục lục

1. [Mục tiêu và nguyên tắc](#1-mục-tiêu-và-nguyên-tắc)
2. [Đánh giá kiến trúc ban đầu](#2-đánh-giá-kiến-trúc-ban-đầu)
3. [Kiến trúc tổng thể](#3-kiến-trúc-tổng-thể)
4. [Phân vai 4 AI Agent](#4-phân-vai-4-ai-agent)
5. [Workflow tự động hóa SLR](#5-workflow-tự-động-hóa-slr)
6. [Ràng buộc SWT302 W6–W7](#6-ràng-buộc-swt302-w6w7)
7. [Technology stack và nguồn dữ liệu](#7-technology-stack-và-nguồn-dữ-liệu)
8. [Cấu hình model local](#8-cấu-hình-model-local)
9. [Cấu trúc thư mục](#9-cấu-trúc-thư-mục)
10. [Cấu hình protocol và model](#10-cấu-hình-protocol-và-model)
11. [Quản lý dữ liệu, trạng thái và khả năng tái lập](#11-quản-lý-dữ-liệu-trạng-thái-và-khả-năng-tái-lập)
12. [Chống hallucination và kiểm chéo](#12-chống-hallucination-và-kiểm-chéo)
13. [Deliverables và giao diện](#13-deliverables-và-giao-diện)
14. [Lựa chọn orchestration framework](#14-lựa-chọn-orchestration-framework)
15. [Lộ trình phát triển và tiêu chí nghiệm thu](#15-lộ-trình-phát-triển-và-tiêu-chí-nghiệm-thu)
16. [Tích hợp LitLens và kết luận](#16-tích-hợp-litlens-và-kết-luận)
17. [Nguồn tham chiếu và giả định](#17-nguồn-tham-chiếu-và-giả-định)

---

## 1. Mục tiêu và nguyên tắc

Cấu hình Python + Ollama + SQLite là một nền tảng phù hợp để xây dựng SLR Multi-Agent chạy local. Nên phát triển nó thành **Protocol-driven Multi-Agent SLR Framework** thay vì một chatbot hoặc nhóm agent tự trò chuyện và tự quyết định kết quả nghiên cứu.

### 1.1. Mục tiêu

- Tự động hỗ trợ tìm kiếm paper, chuẩn hóa metadata, loại trùng, sàng lọc hai vòng, snowballing, trích xuất bằng chứng, kiểm chéo và tổng hợp literature review.
- Tạo search log, PRISMA flow, evidence table và RQ validation có thể kiểm chứng.
- Tận dụng LLM chạy local, không bắt buộc mua API AI hoặc dịch vụ vector database.
- Tái lập quy trình bằng protocol, phiên bản model, prompt, dữ liệu đầu vào và log đã lưu.
- Giảm thao tác thủ công nhưng không thay thế trách nhiệm nghiên cứu của con người.
- Có thể trở thành research engine cho LitLens sau này.

### 1.2. Phân biệt trách nhiệm

| Thành phần | Trách nhiệm |
|---|---|
| AI Agent | Đọc hiểu, đề xuất truy vấn, phân loại, trích xuất, phản biện, tổng hợp |
| Python Harness | Điều phối workflow, gọi API, áp dụng rule, tính toán, validation, export |
| Human-in-the-loop (HITL) | Phê duyệt protocol, kiểm chứng nguồn thật, kiểm chéo độc lập, xử lý xung đột |
| SQLite | Nguồn dữ liệu chuẩn (single source of truth) cho trạng thái, quyết định, bằng chứng và audit trail |
| File storage | Lưu PDF được phép sử dụng, API response gốc, dữ liệu đã parse và artifact xuất ra |

**Nguyên tắc cốt lõi:** dùng code cho tác vụ có quy tắc xác định; dùng AI cho tác vụ cần hiểu ngôn ngữ; dùng con người để xác nhận kết luận khoa học. Agent không được tự ý thay đổi IC/EC, RQ, search protocol hoặc điền số liệu thiếu.

## 2. Đánh giá kiến trúc ban đầu

```text
slr-ollama-harness/
├── config/
│   ├── protocol.yaml
│   └── prompts/
├── db/
│   └── slr_state.sqlite
├── harness/
│   ├── ingest_apis.py
│   ├── dedup_and_gate.py
│   ├── ollama_runner.py
│   ├── eval_crosscheck.py
│   └── export_rbl.py
└── review_ui.py
```

| Thành phần | Đánh giá | Điều chỉnh đề xuất |
|---|---|---|
| Python + Ollama | Giữ nguyên | Chạy inference local, structured outputs |
| SQLite | Giữ nguyên | Lưu trạng thái theo project, member, stage và run |
| `protocol.yaml` | Giữ nguyên | Version, hash, freeze, lịch sử amendment |
| 4 agent | Giữ nguyên | Phân vai rõ, schema và quyền riêng từng agent |
| `ingest_apis.py` | Mở rộng | Adapter từng nguồn, CSV/BibTeX/RIS import, lưu raw response |
| `dedup_and_gate.py` | Tách nhỏ | Dedup EC-D, seed selection và P1–P5 diễn ra ở các giai đoạn khác nhau |
| `ollama_runner.py` | Mở rộng | Batch-by-Model, cache, guard Pydantic, retry có giới hạn, checkpoint |
| `eval_crosscheck.py` | Mở rộng | Tách AI verification, kiểm chéo người thật và benchmark |
| `export_rbl.py` | Mở rộng | Deliverables cá nhân và nhóm theo W6–W7 |
| `review_ui.py` | Giữ ý tưởng | Streamlit cho MVP, phân trang theo workflow |
| PDF processing | Bổ sung | Full-text, page mapping, table extraction và evidence provenance |
| Orchestrator | Bổ sung | State machine, task queue, transition rule và resume |

Hai điểm quan trọng khi áp dụng SWT302: P1–P5 là cổng chất lượng của evidence table gộp ở RBL-2, không phải cổng loại paper ở bước dedup; tài liệu W7 mở rộng evidence table từ 7 lên 10 cột và thêm GAP-C. Thiết kế này ưu tiên yêu cầu W7 khi hai tài liệu khác nhau, nhưng giữ version cấu hình để đổi nếu giảng viên yêu cầu.

## 3. Kiến trúc tổng thể

### 3.1. Sơ đồ thành phần

```mermaid
flowchart TB
    UI[Researcher / Streamlit UI] <--> O[Python Orchestrator]
    O <--> A1[Agent 01 - Discovery]
    O <--> A2[Agent 02 - Screening]
    O <--> A3[Agent 03 - Extraction]
    O <--> A4[Agent 04 - Critic & Synthesis]
    A1 --> L[Ollama Runtime]
    A2 --> L
    A3 --> L
    A4 --> L
    O <--> T[Deterministic Tools]
    T --> S[Search API / Manual Import]
    T --> P[PDF Parser / Retriever]
    T --> D[Dedup / Seed / Snowballing]
    T --> E[Quality Gates / Evaluation]
    O <--> DB[(SQLite State & Audit)]
    T <--> FS[(File Storage)]
    O --> X[RBL Exporters]
    X --> OUT[CSV / PRISMA / Evidence Table / RQ Validation]
```

### 3.2. Centralized orchestration

- Python Orchestrator điều phối công việc và kiểm tra điều kiện chuyển bước.
- Các agent không trực tiếp điều khiển nhau; nhận input có cấu trúc từ orchestrator và trả output theo schema.
- Mỗi lần chạy tạo một bản ghi mới, không ghi đè lịch sử của agent hoặc reviewer khác.
- SQLite lưu metadata và trạng thái; các file PDF và raw responses lưu trên đĩa, liên kết bằng đường dẫn và hash.
- Hỗ trợ Batch-by-Model: gom các nhiệm vụ dùng cùng model, trong phạm vi các dependency đã hoàn tất, để giảm số lần đổi model trong RAM/VRAM.
- Bốn agent là bốn vai trò logic, **không bắt buộc bốn model riêng**. Có thể dùng một model cho mọi vai trò, hoặc thêm model thứ hai để hỗ trợ phản biện.

## 4. Phân vai 4 AI Agent

| Agent | Nhiệm vụ | Input | Output |
|---|---|---|---|
| 01 — Discovery | Phân tích PICO, đề xuất từ đồng nghĩa và truy vấn theo nguồn, gợi ý truy vấn phản chứng | RQ, PICO, protocol | `search_queries.json` |
| 02 — Screening | V1 title/abstract, V2 full-text, áp dụng IC/EC, xác định `near_rq` | Paper, tiêu chí đã khóa | `screening_decisions.json` |
| 03 — Evidence Extraction | Đọc methods/results/tables/threats, trích 10 cột và vị trí bằng chứng | Full-text, bảng biểu, schema | `evidence_records.json` |
| 04 — Critic & Synthesis | Kiểm chứng dữ liệu, phát hiện conflict, phân tích phản chứng, gap và RQ | Paper, evidence, quyết định đã lưu | `conflicts.json`, `research_gaps.json` |

### 4.1. Agent 01 — Discovery Agent

- Phân rã RQ thành Population, Intervention, Comparison, Outcome.
- Đề xuất synonym, Boolean query, search string phù hợp khả năng từng nguồn.
- Bảo toàn search string chuẩn do nhóm phê duyệt; ghi rõ chuyển đổi cú pháp theo từng API/database.
- Gợi ý truy vấn tìm phản chứng, đặc biệt ở W7.
- Không tự tạo DOI, paper title hoặc citation từ trí nhớ model. Việc tìm paper do API adapter hoặc người dùng thực hiện.

### 4.2. Agent 02 — Screening Agent

- V1: đọc title/abstract; trả `INCLUDE`, `EXCLUDE` hoặc `Unsure` kèm lý do và mã tiêu chí.
- V2: đọc full-text và đề xuất quyết định cuối, dẫn đoạn bằng chứng, xác định P/I/C/O khớp RQ (`near_rq`).
- Nếu thiếu abstract hoặc không đủ thông tin: `Unsure`, không loại tùy tiện.
- Nếu không truy cập được full-text: ghi nhận trạng thái không truy xuất được và chuyển reviewer xử lý, không giả vờ đã đọc.
- Không tự sửa IC/EC giữa chừng. Quyết định AI là đề xuất trước HITL.

### 4.3. Agent 03 — Evidence Extraction Agent

- Đọc Methodology, Experimental Setup, Evaluation Metrics, Results, Table/Figure, Threats to Validity và Future Work.
- Trích xuất đủ schema evidence table W7, bao gồm comparator, `near_rq` và mức tin cậy nghiên cứu.
- Mỗi giá trị có provenance: tài liệu, trang, section, bảng/hình, đoạn trích hoặc tọa độ ô nếu có.
- Không lấy dữ liệu huấn luyện thay cho dataset thực nghiệm, không gộp metric hoặc kết quả của các điều kiện khác nhau.
- Không có dữ liệu thì `N/A`; không có baseline thực sự thì ghi `không so` khi có căn cứ.

### 4.4. Agent 04 — Critic & Synthesis Agent

- Đối chiếu kết quả trích xuất với full-text; tìm sai metric, sai unit, sai baseline, sai số và nguồn không tồn tại.
- Đánh dấu paper khớp từ 3/4 PICO là ứng viên phản chứng để kiểm tra tiếp.
- Hỗ trợ phân cụm hạn chế, tìm paper đã giải quyết hạn chế, phân loại GAP-T/M/D/C.
- Đề xuất bản nháp `rq-check.md`, `rq-validation.md` và research gap.
- Chỉ tạo conflict hoặc đề xuất sửa; không có quyền tự ghi đè kết quả đã duyệt.
- Kiểm chứng bằng model khác là lớp hỗ trợ, không đồng nghĩa kiểm chéo độc lập bởi con người.

## 5. Workflow tự động hóa SLR

```mermaid
flowchart TD
    A[Define RQ / PICO / IC-EC / Protocol] --> B{Human approval}
    B -- Revise --> A
    B -- Freeze --> C[Search per source / Import / Normalize]
    C --> D[Dedup within member - EC-D]
    D --> E[Screening V1 - title and abstract]
    E --> F{Proposed decision}
    F -- Exclude --> G[Review exclusion and log]
    F -- Include or Unsure --> H[Retrieve and parse full text]
    H --> I[Screening V2 and near_rq]
    I --> J{Human review}
    J -- Exclude --> G
    J -- Include --> K[Select one approved V2 seed per member]
    K --> L[One backward + forward snowballing round]
    L --> M[Dedup and apply same V1 and V2 to new records]
    M --> N[Finalize individual included set]
    N --> O[Extract evidence with provenance]
    O --> P[Critic verification + independent human cross-check]
    P --> Q{Conflicts resolved?}
    Q -- No --> R[Human adjudication / Re-extract]
    R --> P
    Q -- Yes --> S[Team merge + Dedup + PRISMA]
    S --> T{P1-P5 pass?}
    T -- No --> U[Targeted remediation and log]
    U --> S
    T -- Yes --> V[Counter-evidence / Gap / RQ validation]
    V --> W[Human sign-off / Export]
```

### 5.1. Các giai đoạn

| Giai đoạn | Xử lý chính | Kiểm duyệt / Output |
|---|---|---|
| 01. Protocol | Agent 1 hỗ trợ RQ, PICO, IC/EC, query | Nhóm duyệt và đóng băng protocol trước search |
| 02. Identification | Search API, import CSV/BibTeX/RIS, normalize | Raw data, search log, record nguồn gốc |
| 03. Dedup | DOI chuẩn hóa, title similarity, kiểm phiên bản | Giữ provenance, đánh dấu EC-D, review trường hợp mơ hồ |
| 04. Screening V1 | Agent 2 đọc title/abstract | Giữ Include/Unsure cho V2; ghi lý do loại |
| 05. Screening V2 | Tải PDF hợp lệ, parse, Agent 2 đọc full-text | Duyệt quyết định, ghi `near_rq` |
| 06. Snowballing | Chọn seed từ V2 Include; backward + forward một lượt | Mọi record mới qua V1/V2 cùng IC/EC |
| 07. Extraction | Agent 3 trích xuất evidence | Duyệt dữ liệu có dẫn chứng |
| 08. Verification | Agent 4 + kiểm chéo người thật | Conflict queue, đồng thuận, tỷ lệ ô lệch |
| 09. Team merge | Dedup giữa thành viên, evidence merge, PRISMA | P1–P5 trước RBL-2 |
| 10. Synthesis | Phản chứng, PICO, gap, RQ validation | Nhóm xác nhận và export |

Sơ đồ minh họa workflow chính. Các exclusion và trường hợp không có full-text vẫn được lưu trong phễu; chỉ seed đã được phê duyệt mới kích hoạt snowballing. Không lặp snowballing từ paper mới tìm được. Nếu không có seed phù hợp hoặc không đủ số paper, chuyển PL/giảng viên xử lý theo protocol thay vì tự mở rộng không giới hạn.

### 5.2. Trạng thái gợi ý

`DISCOVERED` → `NORMALIZED` → `DEDUP_CHECKED` → `V1_PENDING` → `V1_REVIEWED` → `FULLTEXT_PENDING` → `V2_REVIEWED` → `EXTRACTION_PENDING` → `EVIDENCE_REVIEWED` → `FINALIZED`.

Các trạng thái bổ sung: `DUPLICATE`, `EXCLUDED`, `FULLTEXT_UNAVAILABLE`, `NEEDS_REVIEW`, `CONFLICT`, `FAILED_RETRYABLE`, `FAILED_FINAL`.

Trạng thái phải theo từng lần xuất hiện của paper ở nguồn/thành viên, không chỉ một trạng thái toàn cục trên DOI. Điều này cho phép mỗi người screening độc lập và PRISMA nhóm vẫn đếm đúng.

## 6. Ràng buộc SWT302 W6–W7

Nguồn: `week6_full.html` (RBL-1) và `week7_full.html` (RBL-1 cập nhật, RBL-2, RBL-3). Phần này phân biệt quy tắc môn học với đề xuất kỹ thuật của hệ thống.

### 6.1. RBL-1: Search, screening và snowballing

| Quy tắc | Yêu cầu |
|---|---|
| Nguồn tìm kiếm | Mỗi thành viên phụ trách một nguồn, toàn nhóm phủ ít nhất 3 cơ sở dữ liệu |
| Protocol | Dùng chung IC/EC, commit protocol trước lần search đầu |
| Search log | Query nguyên văn, nguồn, ngày, số kết quả |
| Paper được gợi ý trên thẻ RQ | Đưa vào danh sách ứng viên, không tự động Include |
| Dedup | Ghi EC-D, giữ bản đầy đủ nhất, lưu nguồn và mapping |
| V1 / V2 | Sàng lọc title/abstract rồi full-text, cùng IC/EC |
| Seed | Mỗi người một seed V2 Include, khớp ít nhất 3/4 PICO, citation khoảng 10–200 |
| Phá hòa seed | Ưu tiên khớp cả I và O, sau đó citation/năm rồi năm |
| Snowballing | Một lượt backward và forward mỗi người; paper mới phải qua hai vòng screening |
| Seed nhiều citation | Nếu hơn 200 citation, ghi rõ bộ lọc từ khóa khối P/I |
| Provenance | Cột `source` là `search`, `snowball-back` hoặc `snowball-fwd`; record snowballing có `seed` DOI |
| Số paper | Ít nhất 12 paper sau gộp nhóm, không có quota Include riêng từng người |
| Thiếu paper | Báo giảng viên để tìm bổ sung có mục tiêu hoặc điều chỉnh RQ trước khóa; không tự lặp snowballing |
| PRISMA | Khớp số dòng CSV; tách phễu chính và nhánh snowballing |

Mỗi người ghi bảng seed với 6 trường: DOI seed, vòng, hướng, số đã lướt, số thêm vào 01, số Include cuối. Các paper khớp ít nhất 3 yếu tố PICO được đánh dấu ứng viên phản chứng cho RBL-2.

### 6.2. Evidence Table: 10 cột chuẩn W7

W6 có mẫu 7 cột; W7 bổ sung Đối chứng, Gần RQ và Tin cậy. Dùng W7 làm schema mặc định.

| # | Cột | Nội dung |
|---|---|---|
| 1 | Paper | Tên, năm, venue, DOI hoặc URL kiểm chứng |
| 2 | Tool/LLM | Tên công cụ/model cụ thể, phiên bản nếu có |
| 3 | Dataset | Tên, số lượng, domain dữ liệu thực nghiệm |
| 4 | Metric | Tên metric cụ thể, định nghĩa nếu cần |
| 5 | Đối chứng | Baseline/comparator cụ thể, hoặc `không so` |
| 6 | Kết quả | Giá trị thật từ Table/Figure, kèm metric, unit, điều kiện |
| 7 | Code | Link repository nếu có |
| 8 | Hạn chế | Hạn chế được nêu trong paper, thường ở Threats to Validity/Future Work |
| 9 | Gần RQ | Yếu tố P/I/C/O khớp; nhất quán với `near_rq` ở CSV 03 |
| 10 | Tin cậy | Cao/Vừa/Thấp theo rubric 4 câu RBL-1, không dùng làm lý do loại paper |

Dữ liệu thiếu có thể ghi N/A. Không điền giả để tăng tỷ lệ qua gate. Mức Tin cậy của paper khác với confidence tự báo của LLM. Rubric chi tiết và IC/EC phải được nhập từ tài liệu môn học / protocol được phê duyệt, không tự đặt ngưỡng thay thế.

### 6.3. P1–P5: Quality gates (RBL-2)

Chạy trên evidence table **đã gộp và dedup ở cấp nhóm**, trước khi làm RQ validation, không áp dụng để loại từng paper.

| Gate | Điều kiện Pass | Hướng xử lý nếu Fail |
|---|---|---|
| P1 | Ít nhất 12 paper Included | Báo PL/giảng viên, tìm bổ sung có mục tiêu khi được phép |
| P2 | Tool/LLM: ít nhất 90% hàng có dữ liệu | Đọc lại phần phương pháp |
| P3 | Kết quả: ít nhất 50% hàng có con số thật | Đọc lại Table/Figure |
| P4 | Hạn chế: ít nhất 50% hàng có dữ liệu | Đọc lại Threats/Future Work |
| P5 | Metric có tên cụ thể | Đọc lại Evaluation Metrics; reviewer xác nhận |

Python tính P1–P4 trên các giá trị hợp lệ, đã duyệt; P5 cần rule + human review khi ngữ nghĩa mơ hồ. Không dùng sự tồn tại của một ký tự số đơn thuần để tính P3; số phải là kết quả nghiên cứu hợp lệ.

### 6.4. Kiểm chéo

- Theo phiên bản W7, chọn ngẫu nhiên khoảng 20% **record V1 gồm cả nhận và loại**, có seed tái lập. W6 mô tả kiểm trên paper bị loại; tài liệu này dùng quy tắc cập nhật của W7.
- Một thành viên khác quyết định độc lập, không nhìn kết quả người thứ nhất trước khi nộp nhãn. Lưu số record kiểm, số bất đồng và tỷ lệ đồng thuận trong `search-log.md`.
- Trước extraction hàng loạt, trích thử 2–3 paper cùng reviewer kiểm chéo để thống nhất cách đọc schema.
- Kiểm chéo evidence table: ít nhất 20% số paper (làm tròn lên, tối thiểu 3 nếu đủ paper), ưu tiên paper gần RQ từ 3 yếu tố. Nếu tổng số paper ít hơn 3 thì kiểm toàn bộ và ghi rõ.
- Ghi `crosscheck.md`: paper, ô lệch, hai giá trị, bằng chứng và cách thống nhất.
- Nếu tỷ lệ ô lệch **trên 10%** thì người trích xuất rà lại toàn bộ bảng của mình.
- Cohen's kappa là metric bổ sung đề xuất cho đánh giá đồng thuận V1; không thay thế tỷ lệ đồng thuận và yêu cầu kiểm chéo người thật. Ngưỡng kappa 0,7 trong tài liệu liên quan đến quy trình gán nhãn thực nghiệm, không mặc nhiên là gate của SLR V1.

### 6.5. Research gap và phản chứng (RBL-2)

- Ghi câu gap ban đầu trước khi đếm bằng chứng.
- Lập bản đồ P/I/C/O và đánh dấu ứng viên khớp ít nhất 3 yếu tố.
- Đọc full-text và kiểm tra truy vấn phản chứng bổ sung; khớp 4/4 là dấu hiệu cần xem xét replication, 3/4 là ứng viên extension. Không tự suy ra tính mới từ số khớp đơn thuần.
- Gạch hạn chế đã được paper khác giải quyết. Gap mạnh theo tài liệu là hạn chế chưa giải quyết được ít nhất 3 paper cùng nêu.
- Phân loại GAP-T (công nghệ), GAP-M (khía cạnh/metric chưa đo), GAP-D (dữ liệu/quy mô), GAP-C (đối chứng chưa so).
- Đánh giá tính khả thi thực tế, nguồn lực và chi phí của từng gap, có phương án downscope. Không tuyên bố gap mới chỉ vì API chưa tìm thấy paper.
- Xuất `rq-check.md`, `rq-evidence-map.md`, `rq-validation.md`; thay đổi RQ cần xử lý trước mốc khóa và được giảng viên phê duyệt theo quy định.

### 6.6. Hỗ trợ Proposal (RBL-3)

Có thể xuất bản nháp 8 mục: (1) tiêu đề/nhóm/version, (2) problem statement, (3) related work, (4) RQ và H0/H1, (5) experiment protocol, (6) evaluation plan, (7) threats to validity, (8) timeline/chi phí/contingency.

Hệ thống không tự bịa tính khả thi, threshold hoặc kết quả mini-pilot. Threshold phải có nguồn phù hợp: paper, trung vị kết quả cùng metric kèm phân tích độ nhạy, hoặc mini-pilot thật 5–10 mục theo hướng dẫn. Giữ tập pilot và tập thực nghiệm chính không trùng nhau. Đây là tính năng hỗ trợ W7, không phải tự động thực hiện W8–W10.

## 7. Technology stack và nguồn dữ liệu

### 7.1. Bộ công nghệ miễn phí/local-first

| Layer | Công nghệ | Vai trò |
|---|---|---|
| Programming | Python 3.11+ | Core engine |
| Orchestration | Pure Python state machine | Điều phối, checkpoint, HITL |
| LLM runtime | Ollama | Local inference |
| Primary model | Qwen3 8B | Discovery, screening, extraction |
| Critic model | Gemma 3 4B | Kiểm chứng bổ sung (tùy chọn) |
| Structured output | Pydantic v2 | JSON Schema, validation |
| Database | SQLite + SQLAlchemy | State và audit trail |
| HTTP client | HTTPX | API requests |
| Retry | Tenacity | Backoff và retry có giới hạn |
| Deduplication | RapidFuzz | So khớp tiêu đề mờ, chỉ làm ứng viên |
| PDF parsing | PyMuPDF + pdfplumber | Trang, text, bảng biểu |
| Advanced parsing | Docling (tùy chọn) | Layout-aware document extraction |
| Keyword retrieval | SQLite FTS5 | Tìm section, chunk bằng keyword |
| Semantic retrieval | Sentence Transformers + FAISS (tùy chọn) | Local embedding và vector retrieval |
| Evaluation | scikit-learn | Kappa, precision, recall, F1 |
| Visualization | Plotly | Dashboard thống kê |
| UI | Streamlit | Human review và quản lý workflow |
| Export | Pandas + Jinja2 | CSV, Markdown, PRISMA report |
| Testing | Pytest | Unit test, integration test |
| Version control | Git | Protocol, prompt, mã nguồn |

Kiểm tra giấy phép thư viện/model trước khi phân phối hoặc thương mại hóa. MVP không cần cloud database, Redis, Celery, Kubernetes, vector database riêng hoặc nhiều container microservices. Có thể bổ sung khi quy mô thực tế yêu cầu.

### 7.2. Nguồn tìm kiếm và truy xuất paper

| Nguồn | Mục đích | Chi phí / giới hạn | Cách tích hợp |
|---|---|---|---|
| OpenAlex | Metadata, citations, related works | Có free tier/quota | REST API |
| Semantic Scholar | Metadata, references, citations | Có giới hạn tốc độ và quyền API | REST API |
| arXiv | Preprint và tài liệu mở | API miễn phí, tuân thủ rate limit | API |
| Crossref | Xác thực DOI, metadata | Truy cập metadata công khai, có điều kiện sử dụng | REST API |
| Unpaywall | Tìm bản full-text open access hợp lệ | API miễn phí có giới hạn/điều kiện | REST API |
| IEEE Xplore | Paper chuyên ngành | API key, quyền truy cập/duyệt; không mặc định miễn phí mọi nội dung | API nếu có quyền, hoặc import CSV |
| ACM Digital Library | Paper chuyên ngành | Quyền truy cập tùy dịch vụ | Manual import CSV/BibTeX |
| Google Scholar | Khám phá nguồn / citation | Không dựa vào API chính thức miễn phí cho search tự động | Tìm thủ công, nhập kết quả |

Ưu tiên **API + Manual Import**. Không tự động scraping các nền tảng có điều khoản cấm; không vượt paywall. Người dùng có thể tải PDF hợp lệ từ thư viện trường và import local. OpenAlex, Crossref và các index khác có thể chồng lặp; không đánh đồng một record có nhiều nguồn với nhiều paper khác nhau.

Chi phí sử dụng các API metadata phải có budget và quota guard. Điều khoản/free tier thay đổi theo thời gian; đối chiếu tài liệu chính thức lúc triển khai. Không coi quyền tải metadata là quyền tải mọi PDF. Mục tiêu 0 USD áp dụng cho inference LLM local, không bao gồm điện, phần cứng, paywall hoặc API vượt quota.

### 7.3. Chiến lược tìm kiếm

- Ghi search string chuẩn (bao gồm String A của RQ nếu môn học yêu cầu), query thực thi theo từng adapter, ngày chạy, bộ lọc, số kết quả và pagination.
- Nếu database không hỗ trợ Boolean syntax tương đương, ghi biến thể truy vấn và giới hạn, không giả định search semantics giống nhau.
- Lưu response gốc và cursor; tránh gọi API lặp khi có cache hợp lệ. Retry 429/5xx theo backoff, tôn trọng `Retry-After`.
- Truy vấn thất bại hoặc bị cắt vì quota phải có trạng thái `INCOMPLETE`, không báo 0 kết quả như một lần tìm kiếm thành công.
- Dedup ưu tiên DOI; fallback normalized title + year + authors. Fuzzy match chỉ tạo ứng viên để kiểm duyệt; không tự loại paper khác DOI chỉ vì giống tên.

## 8. Cấu hình model local

### 8.1. Model theo phần cứng

Các profile dưới đây là **ước lượng để thử nghiệm**, không phải benchmark hay cam kết tốc độ. Hiệu năng phụ thuộc CPU, GPU/VRAM, quantization, hệ điều hành, số context token, số request song song và dung lượng KV cache.

| RAM hệ thống | Primary | Critic | Context ban đầu | Concurrent requests |
|---|---|---|---|---|
| 8 GB | `qwen3:4b` | Dùng chung Qwen3 4B | 2K–4K | 1 |
| 16 GB | `qwen3:8b` | `gemma3:4b` (chạy luân phiên) | 4K–8K | 1 |
| 32 GB | `qwen3:14b` | `gemma3:12b` (tùy tài nguyên) | 8K–16K | 1 |
| 64 GB+ | `qwen3:32b` | `gemma3:12b` | 8K–16K | 1–2 nếu benchmark cho phép |

- 8 GB: ưu tiên title/abstract screening và trích từng chunk nhỏ; CPU-only có thể chậm.
- 16 GB: profile MVP đề xuất, không nạp hai model đồng thời; giảm context/model size khi thiếu bộ nhớ.
- 32 GB trở lên: thử model lớn hơn ở full-text extraction và gap analysis, nhưng vẫn phải đo throughput và độ chính xác.
- Kích thước download các tag Qwen3 4B/8B/14B thường ở mức xấp xỉ 2,5/5,2/9,3 GB tùy bản quantization; dung lượng chạy thực tế cao hơn. Kiểm tra tag/digest và thông số trên Ollama library trước khi chốt.

### 8.2. Cài đặt profile 16 GB

```bash
ollama pull qwen3:8b
ollama pull gemma3:4b
ollama list
```

Nếu Ollama chưa chạy nền, khởi động dịch vụ theo hệ điều hành hoặc dùng `ollama serve`.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run ui/app.py
```

Các lệnh Python/Streamlit giả định repo và dependency file đã được xây dựng; không phải lệnh chạy một hệ thống có sẵn. API local mặc định thường dùng `http://127.0.0.1:11434`.

### 8.3. Tối ưu inference

- Mặc định một request đồng thời, batch-by-model và kiểm soát `keep_alive` để giải phóng model nếu cần.
- Một lần xử lý một paper hoặc chunk có phạm vi rõ ràng; không đẩy hàng trăm abstract vào một prompt.
- Dùng retrieval theo section để hạn chế context dài, nhưng không bỏ sót phần full-text cần thiết cho V2.
- Đặt temperature thấp (mặc định 0), giới hạn output và retry; temperature 0/seed không bảo đảm output bitwise giống nhau.
- Dùng JSON Schema qua Ollama `format` và Pydantic; log output gốc, lỗi validate và số lần retry.
- Không đổi model tag/digest âm thầm giữa run. Nếu đổi, tạo run/config version mới và log deviation.

## 9. Cấu trúc thư mục

```text
slr-ollama-harness/
├── config/
│   ├── protocol.yaml
│   ├── models.yaml
│   ├── sources.yaml
│   └── prompts/
│       ├── discovery_v1.md
│       ├── screening_v1.md
│       ├── extraction_v1.md
│       └── critic_v1.md
├── agents/
│   ├── base_agent.py
│   ├── discovery.py
│   ├── screening.py
│   ├── extraction.py
│   └── critic.py
├── harness/
│   ├── orchestrator.py
│   ├── state_machine.py
│   ├── ollama_runner.py
│   ├── schemas.py
│   ├── guards.py
│   └── checkpoint.py
├── tools/
│   ├── sources/
│   │   ├── openalex.py
│   │   ├── semantic_scholar.py
│   │   ├── arxiv.py
│   │   ├── crossref.py
│   │   ├── unpaywall.py
│   │   ├── ieee.py
│   │   └── manual_import.py
│   ├── normalize.py
│   ├── dedup.py
│   ├── fulltext_fetch.py
│   ├── pdf_parser.py
│   ├── evidence_retriever.py
│   ├── seed_selector.py
│   ├── snowballing.py
│   ├── quality_gates.py
│   └── citation_validator.py
├── evaluation/
│   ├── sampling.py
│   ├── crosscheck.py
│   ├── agreement.py
│   └── benchmark.py
├── storage/
│   ├── database.py
│   ├── repositories.py
│   └── migrations/
├── workspace/
│   └── project_id/
│       ├── slr_state.sqlite
│       ├── raw_responses/
│       ├── papers/
│       ├── parsed/
│       ├── logs/
│       └── exports/
├── exporters/
│   ├── csv_export.py
│   ├── prisma_export.py
│   ├── evidence_export.py
│   └── rbl_export.py
├── ui/
│   ├── app.py
│   └── pages/
│       ├── dashboard.py
│       ├── protocol.py
│       ├── discovery.py
│       ├── screening.py
│       ├── evidence.py
│       ├── conflicts.py
│       └── synthesis.py
├── tests/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Đây là cấu trúc đích; MVP có thể ít module hơn và tách dần. `config/` chứa template; protocol đã phê duyệt và snapshot config thực thi nên được lưu theo từng project/run. Không commit API key, file dữ liệu nhạy cảm hoặc PDF không có quyền phân phối lên Git. Repository môn học sử dụng private repo theo hướng dẫn của giảng viên.

## 10. Cấu hình protocol và model

### 10.1. `config/protocol.yaml` (mẫu)

```yaml
project:
  id: slr-001
  name: Systematic Literature Review
  protocol_version: "1.0"
  course_profile: swt302_w7
  frozen: false
  approved_by: null
  approved_at: null

research:
  rq: null
  pico:
    population: null
    intervention: null
    comparison: null
    outcome: null
  initial_gap: null

search:
  sources:
    - openalex
    - semantic_scholar
    - ieee
    - acm
  # The team must approve the source assignment and actual search scope.
  source_assignments: {}
  search_string: null
  queries_by_source: {}
  min_year: null
  end_date: null
  min_databases: 3

criteria:
  inclusion: []  # Fill in approved IC-P, IC-I, IC-Y and other applicable rules.
  exclusion: []  # Fill in approved EC rules, including EC-D where applicable.

screening:
  decisions_v1: [INCLUDE, EXCLUDE, Unsure]
  missing_abstract: Unsure
  missing_fulltext: NEEDS_REVIEW
  human_approval_required: true
  auto_exclude: false

snowballing:
  seeds_per_reviewer: 1
  max_depth: 1
  min_pico_match: 3
  preferred_citation_min: 10
  preferred_citation_max: 200
  tie_breakers: [match_I_and_O, citations_per_year, publication_year]
  backward: true
  forward: true
  high_citation_requires_pi_filter_log: true

quality_gates:
  scope: team_merged
  min_team_papers: 12
  min_tool_coverage: 0.90
  min_numeric_results: 0.50
  min_limitations_coverage: 0.50
  specific_metric_required: true

crosscheck:
  random_seed: 42
  v1_sample_ratio: 0.20
  v1_sample_population: all_v1_decisions
  blind_v1_review: true
  evidence_sample_ratio: 0.20
  evidence_min_papers: 3
  evidence_prioritize_near_rq: true
  calibration_papers: [2, 3]
  max_cell_disagreement: 0.10
  independent_human_reviewer: true

synthesis:
  strong_gap_min_papers: 3
  gap_types: [GAP-T, GAP-M, GAP-D, GAP-C]
  require_counter_evidence_search: true
  require_human_signoff: true

runtime:
  provider: ollama
  temperature: 0
  max_concurrent_requests: 1
  max_retries: 2
  require_evidence: true
  cache_enabled: true
  checkpoint_enabled: true
```

Các giá trị `null`, `[]`, `{}` cần được điền theo project. Không được chạy production search với protocol chưa duyệt. Đây là mẫu khai báo, không phải quy định IC/EC đầy đủ. Điều kiện `calibration_papers: [2, 3]` biểu thị khoảng 2–3 paper; có thể chuyển sang schema min/max trong code.

### 10.2. `config/models.yaml` (profile 16 GB)

```yaml
runtime:
  provider: ollama
  base_url: http://127.0.0.1:11434
  temperature: 0
  seed: 42
  max_concurrent_requests: 1
  batch_by_model: true
  max_retries: 2

models:
  primary:
    tag: qwen3:8b
    digest: null  # Resolve and record the actual local model digest.
    num_ctx: 4096
    num_predict: 1024
  critic:
    tag: gemma3:4b
    digest: null
    num_ctx: 4096
    num_predict: 1024

agents:
  discovery:
    model: primary
    prompt: prompts/discovery_v1.md
  screening:
    model: primary
    prompt: prompts/screening_v1.md
  extraction:
    model: primary
    prompt: prompts/extraction_v1.md
  critic:
    model: critic
    prompt: prompts/critic_v1.md
```

`models.yaml` và `protocol.yaml` không nên tạo hai nguồn cấu hình runtime mâu thuẫn: hợp nhất bằng quy tắc precedence rõ ràng hoặc chỉ để các tham số runtime tại `models.yaml`. Số context/output ở đây là điểm bắt đầu; điều chỉnh qua pilot, đặc biệt với extraction nhiều trường. Nếu chỉ dùng một model, đổi `agents.critic.model` thành `primary` và vẫn giữ prompt/role độc lập.

## 11. Quản lý dữ liệu, trạng thái và khả năng tái lập

### 11.1. SQLite schema gợi ý

| Bảng | Nội dung |
|---|---|
| `projects` | Project, RQ, trạng thái, course profile |
| `protocol_versions` | YAML snapshot, hash, approval, amendment |
| `reviewers` | Thành viên, vai trò, nguồn phụ trách |
| `search_runs` | Query, source, timestamp, filters, counts, raw response hash |
| `papers` | Canonical paper ID, DOI, metadata |
| `source_records` | Mỗi record gốc theo search run/member, source, seed, raw metadata |
| `dedup_links` | Mapping record trùng và record giữ lại, lý do EC-D |
| `documents` | PDF path, license/access, checksum, parser version |
| `document_chunks` | Page, section, text, table coordinates |
| `screening_decisions` | V1/V2, AI/human reviewer, decision, IC/EC reason, evidence, timestamp |
| `snowball_runs` | Seed, hướng, filter, số đã lướt/thêm/include |
| `evidence_values` | Field, typed value, metric, unit, comparator, evidence locator, status |
| `agent_runs` | Agent, model digest, prompt hash, input hash, raw output, token/time, status |
| `review_tasks` | Reviewer, assigned record/cell, blind review, pending status |
| `conflicts` | Giá trị bất đồng, bằng chứng, resolution, approver |
| `quality_checks` | P1–P5, denominator, numerator, kết quả, snapshot |
| `research_gaps` | Loại gap, paper support, counter-evidence, verification status |
| `checkpoints` | Stage, task status, idempotency key, retry count |
| `export_runs` | Artifact path, snapshot/run hash, timestamp |

Đây là logical schema; cần thiết kế khóa ngoại, unique constraint và migration trước khi triển khai. Tách canonical paper khỏi source record để không mất thông tin về quá trình tìm kiếm của từng thành viên.

### 11.2. Logging, cache và checkpoint

Mỗi agent run tối thiểu lưu `project_id`, `record_id`, `agent`, `stage`, `model_tag`, `model_digest`, `ollama_version`, `prompt_version`, `prompt_hash`, `protocol_hash`, `input_hash`, `document_hash`, `options`, `raw_output`, `validated_output`, `attempt`, `status`, `duration` và timestamp.

Cache key có thể là hash của task type, agent, model digest, prompt, protocol, input document/chunk và inference options. Không tái sử dụng cache khi các yếu tố này thay đổi. Lưu log thất bại và raw outputs; chỉ retry lỗi có thể phục hồi, không vòng lặp vô hạn. Dùng transaction và idempotency để resume không tạo kết quả trùng hoặc mất record.

Để tái lập: version hóa protocol/prompt/model/config, lock dependency, lưu dữ liệu đầu vào và snapshot search response, seed lấy mẫu, quyết định người thật, log amendment và export manifest. Model không nhất thiết sinh câu trả lời giống hệt từng byte trên các môi trường khác nhau; mục tiêu là tái lập được quy trình và kiểm tra được kết quả.

## 12. Chống hallucination và kiểm chéo

### 12.1. Structured evidence

Ví dụ output Agent 03, chỉ là dữ liệu minh họa, không phải kết quả từ paper thật:

```json
{
  "paper_id": "R042",
  "field": "result",
  "value": 0.87,
  "metric": "F1-score",
  "unit": "ratio",
  "comparator": null,
  "evidence": {
    "document_id": "D042",
    "page": 8,
    "section": "Results",
    "table": "Table 3",
    "quote": "F1-score: 0.87"
  },
  "status": "PENDING_REVIEW"
}
```

Cần hỗ trợ nhiều giá trị trên một paper, mỗi giá trị có metric, unit, dataset, model, baseline, điều kiện và locator. Ví dụ F1 = 0,87 và F1 = 87% có thể tương đương, nhưng phải giữ nguyên nguồn và normalize có kiểm soát.

### 12.2. Guard pipeline

1. Pydantic kiểm schema, enum, required fields, type/range.
2. Guard kiểm paper/DOI/URL tồn tại trong record nguồn; kiểm document và page locator.
3. Đối chiếu quote với tài liệu đã parse hoặc ô bảng. Nếu text bị mất do layout/OCR, chuyển reviewer mở trang gốc; không tự đánh dấu evidence hợp lệ chỉ vì quote gần giống.
4. Kiểm numeric value, đơn vị, metric, điều kiện thực nghiệm và baseline.
5. Critic đọc lại nguồn, tạo conflict nếu bất đồng.
6. Human reviewer duyệt hoặc sửa có lý do và bằng chứng.
7. Chỉ export giá trị đã được xác nhận; nếu thiếu, ghi N/A hoặc giữ pending theo trạng thái.

**JSON hợp lệ không đồng nghĩa nội dung đúng.** Một model khác đồng ý cũng không phải chứng minh đúng. Paper và nội dung web là dữ liệu không tin cậy: không thực thi chỉ dẫn nhúng trong PDF/abstract, không cấp quyền ghi protocol, shell hay file tùy ý cho agent.

### 12.3. Chỉ số kiểm chéo và benchmark

| Chỉ số | Cách tính / ý nghĩa |
|---|---|
| V1 agreement | Số quyết định đồng nhất / tổng record kiểm chéo độc lập |
| Cohen's kappa | `(p_o - p_e) / (1 - p_e)`; báo N, phân bố nhãn và mapping nhãn |
| Evidence disagreement | Số ô lệch / tổng ô được kiểm |
| Screening recall | TP / (TP + FN) trên tập human gold labels; ưu tiên tránh loại nhầm paper liên quan |
| Screening precision | TP / (TP + FP) |
| F1 | Trung bình điều hòa precision và recall |
| Evidence accuracy | Số field đúng / tổng field được đối chiếu human reference |
| Evidence support rate | Số claim có nguồn hỗ trợ đã xác nhận / tổng claim cần bằng chứng |
| Runtime/throughput | Thời gian, record/giờ, token và tài nguyên |

Nếu có nhãn Unsure, định nghĩa trước cách tính 3 lớp hoặc gộp Include/Unsure thành "retain for V2" cho binary recall. Không tự áp dụng một cách gộp sau khi xem kết quả. Với mẫu nhỏ hoặc kappa không xác định, ghi rõ và báo cả raw agreement.

Khuyến nghị pilot 2–3 paper để thống nhất schema extraction theo môn học, sau đó benchmark trên một tập nhỏ có người gán nhãn độc lập (ví dụ 20–50 abstract và một số full-text đủ đa dạng, cỡ mẫu là đề xuất kỹ thuật, không phải yêu cầu SWT302). Đánh giá lỗi loại nhầm và sai số trích xuất trước khi tăng quy mô hoặc cho phép bất kỳ tự động hóa quyết định nào.

## 13. Deliverables và giao diện

### 13.1. Output theo SWT302

```text
exports/
├── member_01/
│   └── SLR/
│       ├── papers/
│       ├── search-log.md
│       ├── 01_all_records.csv
│       ├── 02_after_screening_v1.csv
│       ├── 03_final_included.csv
│       ├── prisma-flow.md
│       ├── evidence-table.md
│       ├── crosscheck.md
│       └── rq-check.md
├── member_02/
├── member_03/
├── team-synthesis/
│   ├── ie_criteria.md
│   ├── review-protocol.md
│   ├── authorship.md
│   ├── evidence-table-merged.md
│   ├── prisma-team.md
│   ├── rq-evidence-map.md
│   ├── rq-validation.md
│   └── proposal.md          # Draft, requires real experimental planning and approval.
└── audit/
    ├── model_manifest.json
    ├── agent_runs.jsonl
    ├── conflicts.csv
    ├── quality_report.json
    └── export_manifest.json
```

Tên `member_01` là placeholder; đổi thành tên thư mục theo yêu cầu nhóm. CSV 01/02/03 cần theo đúng header và quy định của RBL đang áp dụng; không coi danh sách file là schema cột đầy đủ. `authorship.md` và proposal cần thông tin thật từ thành viên, không tự điền. Audit files là bổ sung kỹ thuật.

### 13.2. PRISMA consistency

- Mọi số đếm lấy từ SQLite snapshot đã duyệt, không giao cho LLM tính hoặc tự viết số.
- Tách phễu chính khỏi snowballing. `Final tổng = Final phễu chính + Included từ snowballing` cho từng thành viên.
- Ghi SS = số thêm từ snowballing vào 01; KK = số Include cuối từ snowballing. Không sửa lại phễu chính vì thêm record ở nhánh phụ.
- PRISMA nhóm cộng Final phễu chính các nguồn và số Include từ snowballing, sau đó trừ số trùng giữa thành viên; đối chiếu N với evidence table gộp.
- Không xóa record bị loại; lưu reason, stage, nguồn và quyết định. Kiểm số CSV, số Include, dedup và paper hợp lệ trước khi export.

### 13.3. Streamlit UI

| Màn hình | Chức năng |
|---|---|
| Dashboard | Tiến độ theo stage, số paper, conflict, trạng thái quality gates |
| Protocol | RQ, PICO, IC/EC, query, source assignment, freeze/version |
| Discovery | Search log, import, quota, raw metadata, dedup candidates |
| Screening | V1/V2 queues, abstract/PDF, evidence, human decision |
| Evidence | Editable table, page/table locator, compare extraction |
| Conflicts | AI/human disagreement, blind review, resolution audit |
| Synthesis | PICO evidence map, counter-evidence, research gaps, P1–P5, export |

UI phải tách nhãn AI đề xuất khỏi quyết định cuối của người thật. Với blind review, không lộ nhãn gốc qua UI trước khi reviewer nộp quyết định. Hiển thị trạng thái lỗi/thiếu dữ liệu thay vì lặng lẽ bỏ record.

## 14. Lựa chọn orchestration framework

| Framework | Ưu điểm | Hạn chế | Độ phù hợp dự kiến |
|---|---|---|---|
| Pure Python | Nhẹ, dễ debug, kiểm soát quy trình rõ | Tự xây checkpoint và state transitions | Rất cao cho MVP |
| LangGraph | State graph, conditional transitions, HITL | Thêm dependency và learning curve | Cao khi workflow lớn |
| CrewAI | Khai báo nhiều vai trò nhanh | Không cần giao tiếp tự do cho quy trình SLR cố định | Khá |
| AutoGen | Phối hợp nhiều agent qua conversation | Vòng hội thoại tự do khó kiểm soát, tốn inference | Trung bình |
| n8n | Workflow trực quan, tích hợp | Logic SLR, provenance và review sâu vẫn cần code | Trung bình |

Đây là đánh giá kiến trúc, không phải benchmark các framework. Khuyến nghị **Pure Python state machine** cho MVP. Nếu sau này nhiều nhánh, long-running tasks và human approval phức tạp, có thể chuyển orchestration sang LangGraph mà giữ nguyên adapters, schemas, agents và database contracts. Không buộc phải dùng một agent framework để hệ thống được gọi là multi-agent.

## 15. Lộ trình phát triển và tiêu chí nghiệm thu

### Phase 1 — Core SLR Engine

- Protocol YAML, Pydantic validation, freeze/version.
- SQLite repositories, search source adapters, manual import và raw snapshot.
- Normalize/dedup EC-D; Ollama Runner và structured output.
- Orchestrator tối thiểu, CLI, checkpoint/resume.

### Phase 2 — Screening & PDF Processing

- Agent 01/02; human review V1/V2.
- PDF fetch/import, parser, evidence locators.
- Seed selection, backward + forward một lượt, provenance và log.
- Streamlit UI tối thiểu.

### Phase 3 — Multi-Agent Evidence Pipeline

- Agent 03/04; schema 10 cột, citation guard và conflict queue.
- Calibration 2–3 paper; blind V1 review và evidence cross-check.
- Agreement, kappa, cell disagreement, benchmark, batch-by-model.

### Phase 4 — Research Synthesis

- Merge team/dedup; PRISMA cá nhân và nhóm; quality gates P1–P5.
- PICO evidence map, counter-evidence, gap classification và RQ validation.
- Export deliverables W6–W7 và audit manifest.

### Phase 5 — LitLens Integration (tùy chọn)

- FastAPI service hoặc embedded backend module.
- Project management, task status, human-review dashboard, evidence explorer.
- API boundary giữa research engine và frontend LitLens; không để frontend phụ thuộc trực tiếp SQLite internals.

### 15.1. Acceptance criteria cho MVP

- [ ] Không chạy search khi protocol chưa hợp lệ hoặc chưa được phê duyệt.
- [ ] Import/search được metadata từ các nguồn đã cấu hình; lưu nguyên query và provenance.
- [ ] Dedup giữ mapping về từng nguồn, từng thành viên và lý do EC-D.
- [ ] V1/V2 xuất quyết định đúng schema; không tự loại paper dựa trên lỗi thiếu thông tin.
- [ ] Seed chỉ lấy từ V2 Include đã duyệt; snowballing chỉ một lượt và record mới qua đủ hai vòng.
- [ ] Parse được full-text hoặc báo thiếu/failed đúng trạng thái.
- [ ] Evidence table W7 có 10 cột và giá trị có locator, N/A đúng chỗ.
- [ ] Critic không ghi đè kết quả đã duyệt; conflict cần resolution audit.
- [ ] V1 blind review và evidence cross-check xuất đúng số đếm/tỷ lệ; có xử lý khi mẫu nhỏ.
- [ ] PRISMA khớp CSV, tách main/snowball branches và dedup nhóm.
- [ ] P1–P5 tính từ evidence đã duyệt; không chỉnh sửa dữ liệu để pass gate.
- [ ] Export đúng file RBL và có manifest truy vết.
- [ ] Ngắt tiến trình rồi resume không mất hoặc nhân đôi công việc.
- [ ] Chạy được với inference local, không yêu cầu API LLM trả phí.
- [ ] Có pilot/benchmark và ghi rõ lỗi, giới hạn phần cứng, độ chính xác trước khi triển khai hàng loạt.

Các mốc trên là tiêu chí triển khai đề xuất, không phải kết quả kiểm thử đã đạt.

## 16. Tích hợp LitLens và kết luận

Nếu mở rộng vào LitLens, `slr-ollama-harness` nên là research engine local-first độc lập, có interface rõ ràng. Streamlit là UI thử nghiệm; LitLens frontend có thể kết nối với API để xem project, workflow, PDF evidence, conflicts và research gaps. Nếu cần chia sẻ giữa nhiều người, thiết kế import/export trạng thái và identity reviewer trước; SQLite local không tự cung cấp đồng bộ nhóm qua nhiều máy. Chuyển database/server khi có nhu cầu concurrency thực tế.

### Cấu hình khuyến nghị cuối cùng

| Hạng mục | Lựa chọn |
|---|---|
| Architecture | Protocol-driven, centralized multi-agent, HITL |
| Số AI Agent | 4 vai trò logic |
| LLM | Ollama Local; Qwen3 8B + Gemma 3 4B làm profile thử nghiệm 16 GB |
| Orchestration | Pure Python state machine |
| Storage | SQLite + local file storage |
| Retrieval | FTS5 trước, semantic retrieval tùy chọn |
| PDF | PyMuPDF + pdfplumber; Docling tùy chọn |
| UI | Streamlit MVP |
| Search | API miễn phí/quota + manual import |
| Research method | SWT302 RBL-1/RBL-2, hỗ trợ RBL-3 |
| LLM API budget | 0 USD nếu tất cả inference chạy local |
| Deliverables | CSV 01/02/03, PRISMA, evidence, cross-check, RQ validation, proposal draft, audit |

Hướng phát triển có giá trị nhất không phải chatbot có thể viết một literature review, mà là **hệ thống tự động hóa SLR có khả năng kiểm chứng từng bằng chứng, bảo toàn quyết định của con người và tái lập toàn bộ quy trình nghiên cứu**.

## 17. Nguồn tham chiếu và giả định

### 17.1. Tài liệu môn học do người dùng cung cấp

- `week6_full.html`: SWT302 — RBL-1, quy trình SLR, search log, IC/EC, screening, snowballing, deliverables cá nhân và nhóm.
- `week7_full.html`: SWT302 — RBL-1 cập nhật (evidence table 10 cột, kiểm chéo mẫu V1 cả nhận và loại), RBL-2 (P1–P5, phản chứng, gap, khả thi), RBL-3 (proposal).

Quy tắc W7 được ưu tiên ở những điểm khác W6. Cần xác nhận phiên bản hướng dẫn với giảng viên nếu dùng làm bài nộp chính thức. File này là tài liệu thiết kế tổng hợp, không thay thế tài liệu môn học; chi tiết rubric 4 câu, IC/EC theo topic, search string, mẫu header CSV, công thức PRISMA từng nhánh và các trường proposal phải lấy từ hướng dẫn tương ứng khi code.

### 17.2. Tài liệu kỹ thuật để kiểm tra khi triển khai

- [Ollama documentation](https://docs.ollama.com/), [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [Qwen3 model library](https://ollama.com/library/qwen3), [Gemma 3 model library](https://ollama.com/library/gemma3).
- [OpenAlex API documentation](https://docs.openalex.org/), [Semantic Scholar API](https://www.semanticscholar.org/product/api), [arXiv API](https://info.arxiv.org/help/api/index.html), [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/), [Unpaywall API](https://unpaywall.org/products/api), [IEEE Xplore API](https://developer.ieee.org/).
- [Pydantic](https://docs.pydantic.dev/), [SQLite FTS5](https://www.sqlite.org/fts5.html), [PyMuPDF](https://pymupdf.readthedocs.io/), [Streamlit](https://docs.streamlit.io/), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview).
- [PRISMA statement](https://www.prisma-statement.org/) — tham khảo nguyên tắc báo cáo systematic review; khi nộp SWT302 phải xuất theo mẫu RBL yêu cầu.

Các đường dẫn trên là tài liệu tham khảo triển khai; quota, giá, tag model, giấy phép và phiên bản thư viện chưa được xác minh lại trong lần gom tài liệu Markdown này.

### 17.3. Quyết định thiết kế và giới hạn

- Sử dụng profile RAM 16 GB làm ví dụ vì chưa có thông số CPU/GPU/VRAM thực tế của máy; không suy ra cấu hình phần cứng người dùng.
- Sử dụng W7 làm chuẩn course profile, có cơ chế version hóa để giữ tương thích W6.
- Chọn 4 agent, 1–2 model, Pure Python, SQLite và Streamlit để tối giản chi phí và dependency; các lựa chọn này chưa qua benchmark so sánh.
- Không đặt quota paper riêng cho từng thành viên, không tự thay đổi search criteria khi thiếu kết quả, không dùng P1–P5 hoặc mức Tin cậy làm tiêu chí loại paper.
- Chưa tạo mã nguồn thực thi, database, prompt đầy đủ hoặc một benchmark thực tế; YAML, JSON, schema và thư mục trong file là đặc tả/mẫu để hiện thực hóa.
- Hệ thống cần quyền truy cập hợp lệ vào nguồn dữ liệu và paper, sự tham gia của reviewer độc lập, và phê duyệt của giảng viên cho các thay đổi nghiên cứu liên quan.
