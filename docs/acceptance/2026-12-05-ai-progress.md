# Nhật ký nghiệm thu ngày 05/12/2026

Trạng thái hiện hành: bộ cuối61 passed/1 live deselected/2 warnings trong122,85 giây, XML acceptance-final.xml. Biên bản đối chiếu M0–M7 tại 2026-12-05-ai11-acceptance.md, bản được thử ai.16. RQ bài thật đã xuất và kiểm52 tệp/30 ô/12 liên kết; real-rq-validation.json. Cài sạch, Ollama trong venv bản cài, mở lại UI và migration18→19 đã đạt. Luồng cùng RQ trên trình duyệt từ tìm bài đến tải ZIP đạt, có browser-rq-slr.zip. JSON/CSV đánh giá đã đối chiếu với phép đo qua jobs. Chất lượng AI trên holdout thật chưa đo theo điều kiện M7; chẩn đoán một lượt RAG1/5 câu có hỗ trợ, không tự duyệt câu nào. Các đoạn dưới là nhật ký lịch sử, không thay cho phán quyết cuối.

Ruling: Giữ phép đo chất lượng thật chưa đo theo M7 vì chưa có bộ nhãn thật và người dùng đã chọn dữ liệu tổng hợp — không gán fixture thành chất lượng mô hình thực tế — nếu suy rộng sẽ đánh giá sai độ tin cậy trên đề tài mới.

Ruling: Bản SLR pilot dùng nhận định tổng hợp từ ô đã đối chiếu, không tự duyệt năm đề xuất RAG thật chỉ dựa trên cấu trúc citation — bốn câu có vấn đề căn cứ/ngữ cảnh — vẫn cần nhà nghiên cứu duyệt trước công bố.

Tiến độ hồ sơ thật

- VISCOUNTH đã lấy thành công qua Zenodo7808031 sau ACM/Siena403,20 trang. V2 cập nhật từ UNAVAILABLE sang INCLUDE, hiện3 nhận/4 chưa đủ toàn văn hoặc năm. Reviewer AI kiểm độc lập:6.493.867 QA, bộ dữ liệu khác Artpedia, overall macroF1=.61 vàEM=.51, không nhầm với routeraccuracy98,4%.
- real-evidence-primary.json lưu30 ô cho3 bài. Các ô ghép nhiều trang đã thu hẹp diễn giải để khớp trang nguồn, lưu phiên bản mới qua save_evidence. Code=N/A được giải thích là chưa tìm được link trong PDF đã đọc, không xác lập không tồn tại; Vừa/P I O là phán đoán người/agent duyệt.
- real-ai-crosscheck.json và DB ghi đối chiếu AI-only của screening/evidence cùng các giới hạn phương pháp. Không có human signoff.
- Session84054 đang chạy indexing/RAG thật trên3PDF. Nó bắt đầu trước lần chỉnh một số ô nguồn, do đó nếu lỗi stale evidence cần tạo snapshot/lượt mới, không duyệt kết quả dùng ID cũ.
- Truy vấn phản chứng Semantic Scholar429. Truy vấn OpenAlex cụ thể GPT-3/VQA/cultural heritage/failure-or-limitation trả đủ82/82 bản ghi, đã lưu openalex-counter.json, chưa nhập và sàng lọc. Không được đánh dấu đã kiểm phản chứng cho tới khi xử lý lượt này.
- Gói ai.16 đã được tạo sau sửa UIform/key. Session6606 đang chạy suite mới nhất.

Tiến độ sàng lọc và xử lý UI

- script screen_real_acceptance.py đã ghi quyết định cho23 bản ghi:16 loại V1 do năm,7 sang V2,2 nhận toàn văn và5 không truy xuất/không xác minh được năm. Các tiêu đề gần trùng được giữ riêng vì thiếu metadata xác minh. real-screening-audit.json ghi từng quyết định.
- Đã đọc văn bản hai PDF và mở ảnh bảng IOP trang7, GPT-3 trang9. Bảng xác nhận Accuracy/F1 theo loại câu hỏi, không gộp nhầm nhánh QA và pipeline đầy đủ.
- Reviewer acceptance_audit đang kiểm định độc lập metadata, eligibility và nội dung hai PDF. Vai trò reviewer là AI, không phải kiểm định viên con người.
- UI phần assessment đã chuyển sang st.form và thêm key ổn định cho hai expander vì các lần rerun làm mất trạng thái mở. Session55015 đang kiểm lại ca đã thất bại. Thay đổi này có sau ai.15 nên cần gói cuối mới.

Suite và RQ thật

- Suite session62459 kết thúc đạt48 offline,1 live loại,2 cảnh báo trong163,48 giây. Có XML offline-acceptance.xml. Lượt UI mở rộng duyệt/chấm căn cứ thêm sau đó đang được ổn định, không gộp vào kết luận suite cũ.
- RQ thật chốt trước lượt thu thập ở giai đoạn2020–2023 và một nguồn Semantic Scholar. raw response thành công có23 bản ghi, không token tiếp. Metadata request nhiều trường vẫn429. Script run_real_acceptance.py đã phục hồi từ phản hồi thật có sẵn qua source run idempotent,23/23 bản ghi, cursor kết thúc. cached-source-provenance.json nêu thiếu abstract/authors/venue/citationCount.
- Đã tải và parse được hai PDF thật: Visual Question Answering for Cultural Heritage (2020), Is GPT-3 all you need for Visual Question Answering in Cultural Heritage? (2022).
- A Large Visual Question Answering Dataset for Cultural Heritage và Data Collection... chưa có URL mở trong nguồn, VISCOUNTH bị ACM403. Lưu real-pdf-attempts.json. Chưa quyết định toàn văn, trích xuất hay viết kết luận SLR thật.

Kết quả cài sạch và các ca vận hành

- Cài sạch ai.15 session25298 đã kết thúc exit0. start.ps1 nguyên bản của ZIP chạy ở8503 bằng .venv riêng, SLR_ENGINE_DATA riêng và đã bỏ PYTHONPATH/SLR_PYTHON từ ngoài.
- Session53721 kiểm UI clean ai15 đạt tạo dự án và reload, ảnh clean-ai15-app.png. pip check của .venv riêng không thấy lỗi dependency.
- test_ai_extraction_workflow.py đạt1/1: khóa tham chiếu trước start_extraction, hai trang qua worker, đề xuất needs_review, chưa ghi evidence trước duyệt, độ chính xác AI và sau duyệt đều1 trên1 ô tham chiếu.
- Session62459 đang chạy suite. Ca UI RAG mở rộng đã duyệt được nhận định; thao tác checkbox được đổi sang bàn phím để tương tác native accessible thay cho click vào input bị label che. Session15508 đang kiểm lại.

Đáp ứng các điểm reviewer còn thiếu

- Ca UI RAG đã mở rộng để đóng cả UI và worker rồi khởi động lại trên cùng DB khi đang reviewing. Session76453 đạt 1/1 trong31,31 giây. Một trace, chưa có claim chính thức trước duyệt.
- Ca benchmark mới test_ai_benchmark_workflow.py đã đạt qua index_document, freeze_eval_set, queue_retrieval_evaluation, run_next và evaluate_ai. K chốt trong protocol, reference hash chốt trước job. recall@1=0,5 trên hai đoạn, một truy vấn, một lượt rerank. Báo cáo tổng hợp vẫn unmeasured vì các năng lực còn lại chưa có đủ tham chiếu trong fixture này.
- Đáp án truy xuất cố định được lưu tại tests/fixtures/slr/ai/references.json. Test chỉ thay mã tượng trưng bằng ID thật trước khi khóa, không thay nhãn/đáp án sau chạy.
- Session25298 đang cài sạch ZIP ai.15 vào D:/project/slr-engine/tmp/Cài sạch ai15, chưa chỉnh tệp trong bản giải nén.
- Ca thao tác graph UI đã tạo edge qua worker và duyệt được approved. Chưa xác minh xong thu hồi qua control, session32192 đang thử lại tương tác bàn phím.

Rà soát độc lập và phạm vi còn thiếu

- acceptance_audit đã hoàn tất đọc nguồn và bằng chứng. Chưa đủ căn cứ kết luận hết M1–M7. Các điểm phải làm tiếp là fixture AI độc lập khóa trước chạy, benchmark M5 qua đường vận hành thật, restart ở mốc chờ duyệt, thao tác graph qua UI và cài sạch gói cuối.
- Ca UI RAG mới session25359 đạt 1/1 trong 21,85 giây. Hiện chứng minh queue worker, trạng thái reviewing, mở lại màn hình tổng hợp và nút mở trang nguồn.
- Sau nhận xét reviewer, test RQ tổng hợp đã mở rộng thành ba bài, hai bài giữ và một bài loại. Ca mới đạt, kiểm tám ô bằng chứng, số đếm 3/2/1 và hồ sơ xuất. Cần cập nhật ZIP artifact theo lượt mới.
- Các test M5 hiện tại là fixture tính toán lịch sử, không được sử dụng làm bằng chứng đánh giá chất lượng mô hình.

Các kiểm tra báo cáo và UI mới

- Bộ tính đánh giá AI trên fixture lịch sử cố định đã đạt 4/4 gồm báo cáo thiếu đo và ba trường hợp passed/failed, recall@K=0,5, ngưỡng 0,5/0,6, đầu ra screening lỗi vượt 0. Fixture lịch sử được dựng riêng trong snapshot thử, không đại diện chất lượng mô hình thật.
- Reranking đạt 2/2, giữ thứ tự khi timeout và đổi thứ tự đúng điểm cố định.
- Suite session10723 kết thúc 40 đạt/1 lỗi/1 live loại. Lỗi là giả định test retrieval luôn đứng đầu khi hai đoạn có vector giả giống nhau. Đã sửa ca để kiểm đúng recall trong top K. Chạy lại nhóm retrieval/evaluation/reranking đạt 8/8.
- Ca UI RAG session1946 đã chạy worker đến reviewing rồi lỗi phần điều hướng sau reload. Sau reload cần chọn lại Tổng hợp. Đã sửa ca và đang chạy lại ở session25359.
- Reviewer acceptance_audit đang đọc nguồn và bằng chứng độc lập. Tiếp tục nhận kết quả trước kết luận.

Lượt RQ tổng hợp đến hồ sơ

- test_ai_end_to_end.py đã đạt. Protocol thử cố định trước chạy có một bài tổng hợp, bốn trường bằng chứng, tỷ lệ chất lượng và kiểm chéo 100%, tìm phản chứng tổng hợp không có kết quả. Danh tính fixture-primary/fixture-independent là vai trò bộ đáp án tự động trong kiểm thử.
- Đã đi qua protocol, nguồn, V1, PDF, V2, bằng chứng, kiểm chéo, tổng hợp, duyệt giai đoạn và xuất chính thức. Đối chiếu PRISMA một bài, không còn pending, số liệu/nguồn bốn trường đúng, nhận định nối đúng evidence ID và mọi SHA-256 trong manifest đúng.
- Hồ sơ kiểm thử tại artifacts/test-runs/20261205/synthetic-final-slr.zip. Chỉ chứa nghiên cứu tổng hợp để nghiệm thu chức năng.
- package-check.json xác nhận ai.15 khớp 51 tệp runtime Python/CSS và checksum ZIP.
- Session 10723 đang chạy suite mới nhất, XML dự kiến offline-rq.xml. Phần đo AI đầy đủ, UI RAG/Graph và RQ dữ liệu thật vẫn cần hoàn tất.

Kiểm giao diện bản cài

- Session 72939 đạt. Trình duyệt tạo dự án trên bản cài ở 8502, tải lại rồi xác nhận dữ liệu còn. Ảnh installed-app.png đã mở kiểm tra.
- Session 97924 (8501) lỗi do sandbox không ghi được cấu hình ~/.streamlit. Session 76473 (8502) được cấp quyền chạy, hiện phục vụ bản cài thử thành công.
- Phép thử source Semantic Scholar thật trả HTTP 429, lưu semantic-live.json. OpenAlex vẫn bị chặn cursor bằng 401 khi thiếu khóa.
- Bộ offline hiện 39 ca đã đạt, sau đó bổ sung và chạy đạt ca fallback PDF mới. Cần chạy suite cuối sau khi hoàn tất các ca còn thiếu.
- Cần nghiệm thu hết các nhánh báo cáo AI passed/failed/unmeasured, luồng UI RAG/Graph, gói cuối sạch và hồ sơ RQ end to end. Mục tiêu vẫn active.

Cập nhật bản cài và thu thập nguồn

- Bật UTF-8 chưa khắc phục được editable wheel của setuptools trên đường dẫn có dấu. Đã chuyển setup.ps1 sang pip install . --no-deps. Lượt session 2583 đạt, cài slr-engine thành công.
- start.ps1 được thêm --server.headless true vì lượt đầu bị onboarding email Streamlit làm kết thúc. Session 97924 đang phục vụ bản thử ở 8501, health endpoint trả 200. Các script trong thư mục thử ai14 đã được thay nên kết quả này không đại diện ZIP ai14 nguyên bản.
- Gói ai.15 mới chứa các sửa script, model, snapshot và UI hiện hành. Cần đối chiếu và kiểm bản cuối.
- Ca PDF chính hỏng chuyển qua Unpaywall đã đạt cùng ca Semantic Scholar (2/2).
- Truy vấn Boolean VQA/cultural heritage trả tổng 566, trang đầu 100. Kiểm trang tiếp nhận HTTP 401 với thông báo API key required for cursor paging. Đã hỏi người dùng vị trí cấu hình OPENALEX_API_KEY, chưa có trả lời. Chưa được coi 100 bài là toàn bộ tập nguồn.

Kết quả kiểm hồi quy mới nhất

- Session 77227 kết thúc đạt 39 ca offline, 1 live bị loại mặc định, 2 cảnh báo. XML tại artifacts/test-runs/20261205/offline-final.xml. Thời gian 120,56 giây.
- Setup ai.14 đã tái hiện lỗi UnicodeEncodeError trong setuptools editable khi đường dẫn có dấu. Đã thêm PYTHONUTF8=1 vào setup.ps1, đang chạy lại ở session 69207. Lượt thử này dùng bản giải nén đã thay script, cần gói phát hành mới chứa sửa đổi sau khi xác minh.
- Live RAG thật đã đạt ở lượt mới, nguồn thăm dò OpenAlex đã trả dữ liệu. Chưa có kết luận chất lượng SLR cuối.

Cập nhật lượt tiếp theo

- Session live cũ 96488 kết thúc lỗi ReadTimeout sau 436,62 giây. Chạy lại với think=false ở session 33238 đạt 1/1 trong 51,13 giây. Kiểm thực tế gồm embedding, RAG, evidence ID, quote và render PNG trang PDF.
- Đã lưu bản DB của lượt live đã đóng tại artifacts/test-runs/20261205/live-rag.sqlite3 và danh sách model/digest tại models.json cùng thư mục.
- test_ai_graph.py đạt 1/1, kiểm pending, approved, revoked và lịch sử snapshot.
- test_ai_active_learning.py đạt 1/1, kiểm thứ tự khi chưa có nhãn, một lớp, hai lớp và tập unread không mất ID.
- OpenAlex thật trả 10 bản ghi trong truy vấn thăm dò, tổng số nguồn báo 6277. Phản hồi nguyên gốc tại artifacts/test-runs/20261205/openalex-live.json. Đây là trang thăm dò, lượt thu thập chưa hoàn tất.
- Session 77227 đang chạy lại toàn bộ offline sau sửa UI. Session 69256 đang cài môi trường ai.14. Tiếp tục poll các handle hiện có.
- Đang chờ phản hồi tùy chọn về RQ. Ngữ cảnh hiện tại là question answering trong di sản văn hóa. Chưa có hồ sơ SLR thật hoàn chỉnh hay bộ tham chiếu thật.

Cập nhật tiếp theo

- Lượt offline session 61979 kết thúc với 34 đạt, 1 lỗi, 1 live bị loại. Lỗi giao diện lưu bằng chứng đã được sửa bằng key riêng theo paper. Chạy lại ca giao diện cùng ca báo cáo rỗng đạt 2/2 trong 60,52 giây.
- Bốn ca nguồn Semantic Scholar 429/replay, tham chiếu trùng train-holdout, nhận diện model mặc định và báo cáo thiếu số đo đã đạt trong lượt session 14184.
- Session 96488 là lượt live dùng mã trước sửa think=false, vẫn đang chạy khi cập nhật. Session 69256 đang cài gói ai.14 sau khi được cấp mạng. Cần tiếp tục poll đúng các session đó.
- Mã nguồn đã thay đổi sau ai.14 do sửa cấu hình suy luận và trạng thái biểu mẫu. Cần gói mới và đối chiếu nguồn trước nghiệm thu cài cuối.

- Gói ai.14 chứa sửa nhận diện tên model Ollama có tag mặc định. Ca live trước đó đã tái hiện lỗi tên nomic-embed-text so với nomic-embed-text:latest.
- Dịch vụ Ollama 0.40.20 được khởi động ở 11435 với model trên D. Model nomic-embed-text đã tải thành công và trả 768 chiều.
- Snapshot được bổ sung văn bản trang. Ca hồi quy đã tái hiện lỗi nối bằng chứng rồi chạy đạt sau sửa. Snapshot cũ được đọc qua đoạn văn đã đóng băng.
- Các ca tổng hợp về tìm kiếm kết hợp, dự phòng từ khóa, ID bằng chứng bịa và trích dẫn hợp lệ đã đạt trong các lượt chạy riêng.
- Đang cài ai.14 vào thư mục D:/project/slr-engine/tmp/Bản cài ai14. Lần đầu thiếu mạng, lần có quyền mạng đang tải thư viện.
- Đang chạy toàn bộ offline, XML sẽ được ghi tại artifacts/test-runs/20261205/offline.xml.
- Lượt RAG thật đầu tiên sau sửa tên model vẫn đang xử lý. Các lời gọi sinh đang dùng CPU. Mã mới đã thêm think=false và cập nhật prompt hash cho RAG/reranking, cần chạy lại lượt live sau khi lượt cũ kết thúc và đóng gói lại.
- Còn phải hoàn tất các ca dữ liệu tham chiếu, thu thập, active learning, graph, bộ đánh giá, giao diện end to end, kiểm bản cài, RQ end to end và đối chiếu hồ sơ SLR cuối.

Ruling: Nghiệm thu trên mã hiện tại cần gói mới vì ai.11 và ai.12 có trước refactor. Mọi kết quả phải gắn với phiên bản mã khi chạy.
