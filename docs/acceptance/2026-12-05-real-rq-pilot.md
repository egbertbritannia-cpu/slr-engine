# RQ thử nghiệm trên bài thật · 05/12/2026

**Phạm vi:** pilot nghiệm thu quy trình, do AI vận hành và rà soát. Không phải SLR toàn diện sẵn sàng công bố. Chưa có người nghiên cứu ký duyệt và chưa có phép đo chất lượng mô hình trên holdout thật.

**RQ:** Trong giai đoạn 2020–2023, các nghiên cứu visual question answering trong di sản văn hóa sử dụng bộ dữ liệu và phương pháp đánh giá nào?

## Cách thực hiện

Protocol tùy chỉnh được khóa trước lượt nhập chính thức. Các thăm dò API ban đầu đã diễn ra trước thời điểm khóa; đây không phải đăng ký trước nghiên cứu. Snowballing không bật trong protocol thử. Nguồn chính là Semantic Scholar, truy vấn `"visual question answering" AND "cultural heritage"`. API trả đủ 23 bản ghi, không còn token tiếp. Yêu cầu metadata phong phú bị HTTP 429, nên phản hồi thật đã lưu được nhập lại qua cơ chế phục hồi source run; không tự điền abstract/authors còn thiếu.

Tìm phản chứng bổ sung bằng OpenAlex: `"GPT-3" AND "visual question answering" AND "cultural heritage" AND (failure OR limitation)`. Phản hồi đủ 82/82, đã lưu raw và SHA-256, nhập và xử lý toàn bộ. Đây là truy vấn bổ sung hẹp, không chứng minh độ phủ của một chiến lược đa cơ sở dữ liệu. Thử truy vấn OpenAlex rộng hơn gặp yêu cầu API key khi phân trang; 100 kết quả đầu của truy vấn đó không được coi là bộ hoàn chỉnh hoặc đưa vào mẫu này.

105 bản ghi nguồn = 23 + 82. Một bản ghi thiếu tiêu đề được giữ trong sổ lỗi và phân xử không sử dụng; năm 2025 của nó cũng nằm ngoài khoảng thời gian. Bốn bản ghi trùng được gom, còn **100 bài**: **93 loại ở V1**, **7 chuyển V2**, **3 nhận**, **4 chưa đủ toàn văn hoặc năm xuất bản**, không còn quyết định chờ. Bản hội nghị GPT-3 năm 2023 và preprint 2022 được nối qua cùng arXiv `2207.12101`, giữ một đơn vị nghiên cứu; sử dụng PDF preprint. Hai mục Hanbok thiếu năm chưa đủ căn cứ để gom.

Ba PDF được lấy qua IOP, arXiv và Zenodo. VISCOUNTH dùng bản tác giả tại Zenodo sau khi ACM và kho Siena trả 403. Không truy cập được theo những đường đã thử không chứng minh bài không tồn tại ở nơi khác. Hai bài có năm nhưng chưa lấy được toàn văn và hai bài chưa rõ năm được ghi UNAVAILABLE cùng lý do.

## Kết quả trả lời RQ

Số trang dưới đây là số trang vật lý của PDF đã lưu, gồm trang bìa nếu có.

| Nghiên cứu | Dữ liệu đánh giá | Phép đo và kết quả có thể diễn giải |
|---|---|---|
| Bongini và cộng sự, 2020, [Visual Question Answering for Cultural Heritage](https://doi.org/10.1088/1757-899X/949/1/012074) | Tập Artpedia được chú giải trên 30 tranh; câu hỏi hình ảnh, ngữ cảnh và hỗn hợp (tr. 8) | Accuracy và F1 theo token câu trả lời; phân loại nhánh được đo riêng (tr. 7). Accuracy pipeline có router là **0,570** (tr. 8), khác kết quả riêng nhánh QA. |
| Bongini và cộng sự, [Is GPT-3 All You Need…](https://arxiv.org/abs/2207.12101), preprint 2022; bản hội nghị 2023 | Dùng lại tập chia Artpedia của nghiên cứu trước (tr. 6); không phải tái lập trên mẫu độc lập | QA dùng Accuracy/F1; mô tả ảnh còn dùng BLEU1, ROUGE và CIDEr. Bảng tr. 9: câu hỏi hỗn hợp với mô tả chung **0,239/0,360**, mô tả theo câu hỏi **0,256/0,330**. Baseline **0,504/0,417** là nhánh QA của nghiên cứu trước, không phải accuracy pipeline **0,570**. |
| Becattini và cộng sự, 2023, [VISCOUNTH](https://doi.org/10.1145/3590773) | **6.493.867** cặp QA (tr. 12), tiếng Ý/Anh, nhiều loại hiện vật; train 5.195.096, validation 649.385, test 649.386 (tr. 10) | Exact Match và F1 theo chồng lấp từ. Bảng 7 tr. 15: trung bình theo loại câu hỏi của mô hình kết hợp **F1 0,61 / EM 0,51**. Đây không phải 98,4% accuracy của router. Nhánh câu hỏi hỗn hợp vẫn yếu (tr. 14). |

Trong mẫu thu thập được, hai nhóm dữ liệu chính là Artpedia và VISCOUNTH. Các nghiên cứu phân biệt đánh giá chọn nhánh, trả lời câu hỏi và sinh mô tả; báo cáo của chúng không cho phép ghép các con số thành một thước đo chung. Hai bài Artpedia dùng chung tập chia; cả ba bài có tác giả chung, nên không thể coi là ba tái lập độc lập giữa các nhóm. Không thực hiện meta-analysis, không suy ra mô hình tốt nhất cho toàn lĩnh vực.

## Kiểm định và giới hạn

- 30 ô bằng chứng hiện hành, mỗi bài 10 trường, đã đối chiếu PDF/trang và nguyên văn dẫn nguồn. Hai ô Code=N/A là chưa tìm thấy liên kết trong PDF đã đọc; không xác lập không có code. Liên kết VISCOUNTH là kho dữ liệu, chưa kiểm chạy mã. Mức “Vừa” và P/I/O là đánh giá của agent, không phải kết quả của thang risk-of-bias đã thẩm định.
- Một agent khác đã kiểm 23 quyết định V1 ban đầu và toàn bộ 30 ô bằng chứng. Phần 77 quyết định mới từ counter-search chỉ được tự rà soát: dịch vụ phản biện bổ sung báo hết credit. 23/100 đáp ứng số lượng kiểm chéo 20% trong cấu hình, nhưng không phải mẫu ngẫu nhiên mới của tập kết hợp. Không coi agreement/kappa của AI là độ tin cậy giữa các nhà nghiên cứu.
- RAG thật với `qwen3.5:4b` trả 5 đề xuất. Tự rà soát thấy **1/5** được bằng chứng gắn kèm hỗ trợ; có lỗi nhầm loại câu hỏi thành dataset, dẫn “RoBERTa” cho khẳng định về phép đo, và nhầm điểm trung bình chung với điểm câu hỏi hình ảnh. **Không đề xuất nào được tự động duyệt vào SLR cuối.** Tỷ lệ này là chẩn đoán một lượt, không phải ước lượng chất lượng tổng quát hoặc holdout đã đăng ký trước.
- Ba nhận định cuối được tổng hợp trực tiếp từ các ô đã đối chiếu, với 12 liên kết evidence ID. Hồ sơ đã qua cổng xuất của ứng dụng; nhãn “official” trong ZIP chỉ biểu thị trạng thái workflow này, không phải nghiệm thu khoa học của con người.

## Hồ sơ và khả năng kiểm tra lại

Tại `artifacts/test-runs/20261205/` của worktree:

- `real-rq-final-slr.zip`: protocol, log nguồn, sàng lọc, PRISMA, evidence, nhận định và lịch sử kiểm định.
- `real-rq-validation.json`: snapshot/hash ZIP, kiểm 52 tệp theo manifest, 30 ô/trang/quote, ba nhận định và 12 liên kết nguồn.
- `real-rag-result.json` và `real-rag-quality.json`: đầu ra chưa duyệt và nhận xét từng câu, gồm các ví dụ sai.
- `semantic-live-retry.json`, `openalex-counter.json`, `cached-source-provenance.json`, `real-counter-audit.json`, `real-pdf-attempts.json`: bằng chứng thu thập và giới hạn truy cập.
- `real-rq-data/`: SQLite và ba PDF phục vụ truy về trang gốc. ZIP hồ sơ chứa thông tin nguồn; không thay thế kho PDF này.

**Phán quyết:** quy trình thực hiện được từ RQ đến gói kết quả có thể truy nguồn trong phạm vi pilot. Chất lượng của bản tổng hợp đã được rà soát với các giới hạn trên; độ đầy đủ của một SLR công bố và chất lượng mô hình trên dữ liệu thật độc lập **chưa được chứng minh**.
