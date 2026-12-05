# Thiết kế AI cho bản hợp nhất LitLens và SLR Engine

Bản hợp nhất dành cho một người nghiên cứu, giữ giao diện Classic và các bước duyệt của SLR Engine. Phạm vi AI gồm đủ bảy thành phần dưới đây. GraphRAG thuộc phần RAG của bản đầu. Đây là yêu cầu thiết kế cho bản hợp nhất.

| Thành phần | Vai trò trong quy trình | Cách kiểm định đề xuất |
|---|---|---|
| LLM | Dùng tích hợp Ollama hiện có để đề xuất kết quả có cấu trúc. Gắn đề xuất với phiên bản mô hình, prompt và protocol. | Mở một đề xuất, xem được đầu vào, phiên bản và đoạn nguồn. Đầu ra lỗi được chuyển sang hàng chờ duyệt. |
| Agent chuyên trách | Phân vai cho lập protocol, tìm bài, sàng lọc, trích xuất, phản biện và tổng hợp. Mỗi vai trò nhận đầu vào từ một bước xác định và lưu đầu ra để người dùng kiểm tra. | Dừng sau một giai đoạn, mở lại dự án, kiểm tra kết quả rồi tiếp tục từ bước đã duyệt. |
| Active learning | Dùng nhãn giữ hoặc loại mà người dùng đã duyệt để cập nhật thứ tự các bài chờ đọc ở V1. Khi chưa đủ nhãn, dùng thứ tự ban đầu. Người dùng duyệt theo lô ở V1 và từng bài ở V2. | Trên cùng tập bài có nhãn, so sánh số bài phù hợp tìm được sau cùng một lượng bài đã đọc. Kiểm tra mọi bài còn lại vẫn xuất hiện trong hàng chờ. |
| Tìm kiếm kết hợp | Tìm đoạn trong thư viện theo từ khóa và theo nghĩa, rồi hợp nhất kết quả cho từng câu hỏi nghiên cứu. | Dùng câu hỏi có thuật ngữ chính xác và câu hỏi diễn đạt lại. Đo tỷ lệ đoạn tham chiếu tìm thấy trong K kết quả đầu. |
| Reranking | Chấm lại mức liên quan giữa câu hỏi và các đoạn ứng viên trước khi chuyển bằng chứng sang RAG. | Giữ nguyên tập ứng viên, so sánh vị trí đoạn tham chiếu trước và sau khi xếp hạng lại. |
| RAG và GraphRAG | RAG đưa các đoạn truy xuất được vào ngữ cảnh cho LLM và lưu liên kết đến bài, trang, đoạn. Đồ thị chính thức dùng các bài đã duyệt giữ ở V2. Người dùng duyệt từng quan hệ AI đề xuất. | Từ một nhận định tổng hợp, mở được đoạn gốc và quan hệ đã duyệt nếu có. Khi thiếu căn cứ, đầu ra ghi rõ thiếu bằng chứng. |
| Bộ đánh giá AI | Mở rộng pilot sàng lọc với đánh giá truy xuất, xếp hạng, độ chính xác của dữ liệu trích xuất và mức bằng chứng hỗ trợ nhận định. | Báo cáo theo từng giai đoạn, kèm tập tham chiếu, phiên bản và ví dụ sai để người dùng kiểm tra. Ngưỡng đạt được xác định trong protocol trước khi đánh giá. |

Dữ liệu tổng hợp phục vụ nghiệm thu chức năng. Đánh giá chất lượng trên đề tài thật cần một tập bài và đoạn bằng chứng được gán nhãn tham chiếu. Dành riêng tập đánh giá để các nhãn dùng cho active learning không làm sai lệch kết quả đo.
