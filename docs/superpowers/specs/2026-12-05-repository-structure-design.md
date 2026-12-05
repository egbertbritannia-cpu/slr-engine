# Thiết kế tổ chức lại thư mục SLR Engine

Ngày: 05/12/2026, giờ Việt Nam. Trạng thái: đã triển khai theo phê duyệt của người dùng; đã kiểm chứng và đang rà soát cuối.

Thiết kế đã qua một lượt rà soát độc lập trước khi lập kế hoạch. Kết quả thực thi và phạm vi kiểm chứng được ghi trong [biên bản tổ chức thư mục](../../maintenance/2026-12-05-repository-reorganization.md).

## Mục đích và quyết định

Người dùng muốn cấu trúc dự án bài bản hơn sau khi đưa bản ai.16 về main và dọn LitLens. Người dùng đã chọn phương án B: tổ chức cả thư mục bên ngoài và mã nguồn theo nghiệp vụ. Thiết kế này dùng bản main tại commit e7a4677 làm mốc; kiểm tra lại trạng thái Git trước khi thực hiện để bảo toàn thay đổi mới của người dùng.

Mục tiêu là giúp một người dùng/phát triển tìm đúng chỗ cho từng giai đoạn SLR, công cụ AI, tài liệu và bằng chứng kiểm thử; có quy tắc cho phần bổ sung sau này. Đây vẫn là một ứng dụng Python, một giao diện Classic và một kho dữ liệu nghiên cứu.

## Các phương án đã cân nhắc

| Phương án | Nội dung | Đánh đổi |
| --- | --- | --- |
| A | Chỉ gom tài liệu và tệp bên ngoài; giữ workflow phẳng | Ít ảnh hưởng import nhưng chưa giải quyết nhóm module nghiệp vụ |
| B — người dùng chọn | Gom tài liệu và chia mã thành các nhóm nghiệp vụ, AI dùng chung | Dễ tìm và mở rộng hơn; phải cập nhật import, đường dẫn và kiểm chứng bản cài |

Không chuyển sang nhiều dịch vụ hay nhiều package phát hành độc lập: quy mô sử dụng một người hiện tại chưa cần chi phí vận hành đó. Các tên nhóm và bảng ánh xạ chi tiết bên dưới là đề xuất kỹ thuật của người thực hiện, được bao gồm trong bản thiết kế người dùng đã duyệt.

## Phạm vi

- Di chuyển nguyên module đến nhóm mới, cập nhật các import tuyệt đối, import trong hàm, chuỗi monkeypatch và đường dẫn thực thi có liên quan.
- Gom tài liệu kiến trúc và tài liệu môn học; bổ sung chỉ mục giải thích nơi đặt từng loại tệp.
- Cập nhật hướng dẫn, script đóng gói, test và CI khi đường dẫn thay đổi.
- Giữ API hàm, thuật toán, prompt, schema dữ liệu và giao diện trong đợt tổ chức này. Không viết lại app.py/panels.py hoặc tách thêm lớp chỉ để đạt một mẫu kiến trúc.
- Không thêm tính năng AI, nguồn tìm kiếm hay dependency. Không xóa dữ liệu, bản nghiệm thu, bản phát hành hoặc backup phục hồi.

## Cấu trúc đích

```text
slr-engine/
├── README.md
├── pyproject.toml
├── requirements.lock
├── requirements-test.lock
├── src/slr_engine/
│   ├── core/
│   ├── workflows/
│   │   ├── protocol.py
│   │   ├── search/
│   │   ├── screening/
│   │   ├── extraction/
│   │   ├── synthesis/
│   │   ├── review/
│   │   └── reporting/
│   ├── ai/
│   │   ├── active_learning.py
│   │   ├── evidence_graph.py
│   │   ├── rag.py
│   │   ├── reranking.py
│   │   ├── retrieval.py
│   │   ├── agents/
│   │   └── evaluation/
│   └── ui/
│       └── mac/
├── tests/
│   ├── unit/core/
│   ├── integration/
│   │   ├── ai/
│   │   └── core/
│   ├── e2e/
│   ├── fixtures/
│   └── support/
├── scripts/                   # setup.ps1, start.ps1, package.ps1
├── docs/
│   ├── README.md              # Chỉ mục tài liệu
│   ├── architecture/
│   ├── guides/
│   ├── design/
│   ├── testing/
│   ├── acceptance/
│   ├── maintenance/
│   └── superpowers/           # Giữ specs/ và plans/
├── references/coursework/
├── skills/
├── artifacts/test-runs/       # Cục bộ, Git ignore
├── dist/                     # Cục bộ, Git ignore
└── tmp/                      # Cục bộ, Git ignore
```

Các thư mục ẩn .github, .streamlit và .gitignore tiếp tục ở gốc theo công cụ sử dụng chúng. Môi trường .venv và các cache hiện có cũng còn ở vị trí cũ; sơ đồ chỉ tập trung vào cấu trúc cần sử dụng. Không tạo thư mục rỗng hay placeholder cho thành phần chưa có.

## Ánh xạ toàn bộ module workflow hiện có

Mỗi mục dưới đây nhận các file cùng tên từ src/slr_engine/workflow/, trừ khi ghi rõ tên mới. Tạo __init__.py tối thiểu cho các package mới; không dùng nó để import hàng loạt module.

| Thư mục đích | Module hiện tại |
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

Giữ tên file ở đợt này để giảm thay đổi không cần thiết. automation.py, v2.py, extraction.py, synthesis.py và protocol.py có gọi LLM nhưng chứa quy tắc riêng của giai đoạn SLR, nên vẫn thuộc workflows. ai/ chứa những khả năng được truy cập như công cụ truy xuất, đánh giá, graph hoặc agent. Không tạo thêm một bộ hàm trùng lặp giữa hai nhóm.

core/ giữ store, schema, jobs, paths, backup, types, endpoints và dịch vụ Ollama. ui/ giữ đường vào app.py và toàn bộ giao diện Classic; vì vậy lệnh chạy Streamlit hiện tại vẫn hợp lệ.

## Phụ thuộc và tương thích khi chạy

- ui/ gọi workflows/ và ai/; các module nghiệp vụ và AI dùng hạ tầng trong core/.
- ai/ được phép đọc các hợp đồng nghiệp vụ: protocol đã duyệt, bằng chứng, snapshot và điều kiện chất lượng. Đây không phải một thư viện AI độc lập.
- Không đảo chiều các phụ thuộc hiện có hoặc ép thành các tầng mới trong đợt này. So sánh đồ thị import trước/sau khi quy tên mới về tên cũ; không phát sinh chu trình import mới.
- core/worker.py là điểm đăng ký/điều phối các handler. Nó được phép import workflows/ và ai/ trong phần đăng ký hiện tại. Không chuyển nó vào package khác; lệnh python -m slr_engine.core.worker được giữ.
- Đổi toàn bộ lời gọi trong repo sang đường dẫn mới. Không giữ package workflow/ cũ làm lớp chuyển tiếp sau khi kiểm chứng, vì sẽ tồn tại hai nơi có vẻ là nguồn chuẩn. Repo chưa có cam kết API import Python bên ngoài; thay đổi này phải được ghi rõ trong biên bản di chuyển.
- Tên job kind, key, payload, model identity, prompt hash và cấu trúc snapshot không được đổi. Worker mới phải đọc được hàng đợi còn lưu trong kho dữ liệu cũ.
- Rà các tham chiếu động, monkeypatch, cấu hình setuptools và hằng ROOT theo vị trí file; không chỉ thay chuỗi import bằng tìm/thay toàn repo.

## Tổ chức kiểm thử

- tests/test_project.py chuyển tới tests/unit/core/test_project.py.
- tests/integration/test_ai_*.py chuyển vào tests/integration/ai/ và giữ tên file.
- test_recovery.py và test_scale.py chuyển vào tests/integration/core/.
- test_acceptance_core.py tiếp tục ở tests/integration/ vì kiểm nhiều giai đoạn.
- Giữ tests/e2e, tests/fixtures, tests/support, các conftest.py và tests/__init__.py ở vị trí hiện tại. Thêm package marker ở nhóm test mới khi cần để cách import nhất quán.
- Cập nhật tài liệu/lệnh kiểm thử trỏ tới file đã chuyển. Giữ nguyên assertion, đáp án fixture và cách cô lập dữ liệu. Giữ mức chờ khởi động đã điều chỉnh trong đợt refactor trước.

## Tài liệu và tài liệu tham khảo

| Hiện tại | Đích |
| --- | --- |
| SLR_Multi_Agent_Architecture.md | docs/architecture/SLR_Multi_Agent_Architecture.md |
| docs/windows-install.md | docs/guides/windows-install.md |
| week6_full.html | references/coursework/week6_full.html |
| week7_full.html | references/coursework/week7_full.html |
| week7_full_content.md | references/coursework/week7_full_content.md |

Giữ các nhóm docs/design, docs/testing, docs/acceptance, docs/maintenance và docs/superpowers. Thêm docs/architecture/repository-structure.md để ghi quy tắc đặt module, bảng vị trí và ngoại lệ worker; docs/README.md là điểm vào tài liệu; README.md ở gốc chỉ dẫn chạy nhanh và liên kết tới các chỉ mục.

Sửa liên kết tới tài liệu đã chuyển, kể cả trong đặc tả đang dùng và các đường dẫn nội bộ HTML nếu có. Giữ nguyên nội dung chuyên môn của nguồn Week 6/7 và hash của chúng khi chỉ di chuyển. Nếu có đường dẫn nội bộ buộc sửa để hoạt động, ghi riêng thay đổi thay vì tuyên bố hash không đổi.

Trong hồ sơ nghiệm thu cũ, chỉ sửa liên kết điều hướng đang cần truy cập. Đường dẫn mô tả môi trường đã chạy, commit, checksum, số liệu và bằng chứng lịch sử là dữ kiện, không được thay hàng loạt thành đường dẫn mới. Bổ sung ghi chú hoặc bảng ánh xạ trong biên bản mới để phân biệt hiện trạng với lịch sử.

docs/screen-spec.md và các tệp người dùng chưa commit khác được giữ tại chỗ, không tự chỉnh hoặc đưa vào commit này. Có thể liên kết tới tài liệu đó trong chỉ mục nếu đã xác nhận phù hợp, nhưng không coi nó là đầu ra của đợt di chuyển.

## Skill, môi trường và dữ liệu cục bộ

- skills/ giữ tại gốc: đang có Git submodule và đường dẫn skill được người dùng gọi trực tiếp. Đợt này không thay vị trí, nâng cấp hay gộp các skill, không stage các skill chưa được theo dõi.
- Giữ .venv/, bao gồm worktree slr-test-tooling và browser Playwright. Không di chuyển hoặc xóa trực tiếp worktree, không tái tạo .venv để sắp xếp thư mục.
- Giữ các cache công cụ tại vị trí hiện tại để không làm mất đường dẫn đang sử dụng. Thư mục .pytest_cache đang bị Windows từ chối quyền truy cập; không đổi ACL hoặc lấy quyền sở hữu để vượt qua lỗi đó trong đợt này.
- artifacts/test-runs/ dành cho log, trace và bằng chứng có chủ đích; dist/ dành cho gói phát hành; tmp/ dành cho dữ liệu tạm và bản phục hồi cục bộ hiện có. Không di chuyển hoặc dọn tiếp các dữ liệu này trong đợt tổ chức.
- Dữ liệu ứng dụng tiếp tục ở USERPROFILE/SLR-Engine hoặc SLR_ENGINE_DATA. Không đổi cấu hình đó và không di chuyển DB/PDF của người dùng.

## Đóng gói, chuyển đổi và khôi phục

Thực hiện trên main theo lựa chọn trước đó của người dùng; kiểm tra Git sạch với các tệp được theo dõi trước khi bắt đầu và lưu mốc commit hiện tại. Ghi bảng ánh xạ trong biên bản. Di chuyển nhóm module, cập nhật mọi nơi gọi, rồi cập nhật tài liệu/script. Không đưa ứng dụng vào sử dụng khi đang chuyển dở. Dừng các tiến trình SLR do phiên làm việc tự mở trước khi thử worker mới; không tự đóng tiến trình người dùng không xác định được.

Script package tiếp tục dùng danh sách cho phép. Đổi đường dẫn tài liệu đã chuyển, thêm hướng dẫn cấu trúc cần thiết, giữ CSS và chỉ ba script vận hành. Các tài liệu được đóng kèm phải có liên kết tương đối tới nguồn thực sự được đóng kèm, hoặc ghi rõ tài liệu chỉ có trong repo. Không đóng kèm skills, test fixture, DB, PDF riêng, backup hay thư mục tạm.

Không ghi đè ai.17. Sau kiểm chứng, tạo một nhãn phát hành mới chưa tồn tại, mặc định ai.18 nếu còn trống, kèm checksum và bằng chứng. Nếu cần phục hồi mã, dùng mốc Git và danh sách tệp đã chuyển; không dùng reset --hard hoặc clean làm mất các tệp người dùng. Vì không đổi schema hoặc dữ liệu, không cần migration DB mới; xác minh điều đó bằng kiểm tra thực tế.

## Điều kiện hoàn tất

1. Mỗi module trong bảng có đúng một nơi chuẩn. Không còn import hoặc đường dẫn thực thi vào slr_engine.workflow cũ trong mã, test, script và CI; tài liệu lịch sử được ghi rõ ngoại lệ.
2. Import và thu thập test thành công từ checkout chính và bản cài/giải nén; CSS hiện diện. Tổng số ca test và marker được giữ so với mốc trước di chuyển.
3. Bộ unit/integration offline và các E2E hiện có được chạy với dữ liệu cô lập. Kiểm tra RQ từ tìm bài tới xuất snapshot, RAG/graph, giao diện Classic và bàn phím. Báo cáo riêng lỗi môi trường và lần kiểm lại; không gộp chúng thành một lượt xanh.
4. Xác minh worker đọc được kho dữ liệu và job đang chờ do bản trước tạo trên bản sao thử, giữ kind/payload và kết quả. Không dùng kho nghiên cứu thật để thử.
5. Hướng dẫn khởi động, link tài liệu hiện hành, lệnh test và CI dùng đúng đường dẫn. Link nguồn Week 6/7 truy cập được; tệp nguồn giữ nguyên nội dung trừ sửa liên kết nội bộ đã ghi nhận.
6. Gói mới qua CRC/SHA256, đối chiếu toàn bộ Python/CSS, kiểm tra danh sách tệp, import từ bản giải nén và thử khởi động ứng dụng/worker. Không có dependency mới hoặc dữ liệu riêng.
7. Có biên bản ánh xạ, kết quả kiểm chứng và commit cục bộ. Không push, không triển khai lên dịch vụ bên ngoài trong đợt này.

## Phần giao người thực hiện quyết định

Thứ tự di chuyển từng nhóm, tên commit, tên thư mục bằng chứng theo thời điểm và cách viết kiểm tra import/link có thể chọn khi lập kế hoạch. Nếu phát hiện phụ thuộc ngoài repo hoặc buộc đổi schema, thuật toán hay cách sử dụng, phải báo rõ phạm vi mới trước khi làm. Việc duyệt thiết kế này cho phép tổ chức theo các ranh giới ở trên; kế hoạch thực thi được viết ở bước kế tiếp.
