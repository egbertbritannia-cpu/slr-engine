# Mẫu hồ sơ test và nghiệm thu SLR Engine

Trạng thái hiện tại của tất cả dòng: **chưa chạy**. Điền mã phiên bản, ngày, người thực hiện, cấu hình máy/model, đầu vào, bằng chứng và kết quả thực tế khi được yêu cầu thực hiện. Không đánh dấu đạt chỉ vì có code hoặc công cụ.

| Mã | Module / tình huống | Đầu vào và thao tác | Điều kiện đạt cần đối chiếu | Công cụ | Trạng thái / bằng chứng |
|---|---|---|---|---|---|
| M1 | Đề tài, protocol và checkpoint | Tạo/sửa/duyệt protocol; dừng và mở lại | Phiên bản, điều kiện bắt buộc, lý do sửa và bước cần rà lại hiển thị đúng | pytest, Playwright | Chưa chạy / — |
| M2 | Tìm, nhập và gộp trùng | CSV/RIS/BibTeX, OpenAlex giả có phân trang/lỗi; DOI trùng/xung đột | Giữ nguồn, trạng thái lỗi, phân xử; số liệu khớp đáp án độc lập | pytest, Playwright | Chưa chạy / — |
| M3 | V1 và pilot | Pilot, hai nhánh, abstract thiếu, đề xuất sai/lệch nguồn | Thiếu dữ liệu không tự loại; pilot/gate đúng protocol; duyệt và lịch sử tách AI | pytest, Playwright | Chưa chạy / — |
| M4 | V2 và PDF | PDF có chữ/trang trống/hỏng, thiếu PDF, đổi PDF | Duyệt từng bài có dẫn trang; thiếu/không đọc được được báo, dữ liệu cũ cần xem lại | pytest, Playwright | Chưa chạy / — |
| M5 | Snowball | Seed, trích dẫn hai hướng, phân trang và trùng | Giữ seed/hướng/nguồn; bài mới qua V1 và V2 theo protocol | pytest, Playwright | Chưa chạy / — |
| M6 | Evidence | Bằng chứng có số liệu, nguồn thiếu, phản chứng và parser lỗi | Giá trị truy ngược được tới trang/đoạn; thiếu thì báo thiếu, không tự điền | pytest, Playwright | Chưa chạy / — |
| M7 | Kiểm chéo / phân xử | Mẫu mù, người giả lập bất đồng, hai gói đóng góp | V1 không lộ nhãn; lưu bất đồng, xử lý và nguồn gốc thành viên | pytest, Playwright | Chưa chạy / — |
| M8 | Tổng hợp và xuất | Snapshot, PRISMA, CSV, gate P1–P5, nháp/chính thức, phản chứng | Số đếm và bằng chứng khớp đáp án; bản nháp nêu việc thiếu; chính thức chỉ khi đủ điều kiện | pytest, Playwright | Chưa chạy / — |
| R1 | Dừng/tiếp tục | Dừng worker sau lưu handler, trước ghi tiến độ; khởi động lại | Không mất hoặc nhân đôi quyết định và bản ghi | pytest, fake service | Chưa chạy / — |
| R2 | Dữ liệu bền vững | Đóng/mở, backup/restore sang thư mục mới, đường dẫn tiếng Việt/khoảng trắng | Mở được dữ liệu đúng, không chạm dữ liệu thật | pytest, Playwright | Chưa chạy / — |
| R3 | Đầu vào thay đổi | Sửa protocol, quyết định V1 hoặc PDF sau duyệt | Các kết quả phụ thuộc được đánh dấu cần rà; bản xuất cũ còn truy vết | pytest | Chưa chạy / — |
| R4 | Tái lập snapshot | Xuất hai lần từ cùng snapshot | Số đếm, bản ghi, bằng chứng và liên kết nguồn giống nhau | pytest | Chưa chạy / — |
| R5 | Lỗi/giới hạn nguồn | 429, 500, timeout, JSON sai, quota, thiếu trang | Báo lỗi, không tự duyệt, tiếp tục có kiểm soát và không nhân đôi | pytest, fake service | Chưa chạy / — |
| E1 | Cài trên Windows đích | Cài mới, cấu hình Ollama, tạo project và mở lại | Hướng dẫn đủ; dữ liệu còn sau khi mở lại; backup/restore được | Thao tác người dùng | Chưa chạy / — |
| E2 | Nguồn thật | OpenAlex truy vấn nhỏ đã cho phép và một nguồn nhập ngoài | Theo dõi chi phí, truy vết nguồn, ghi lỗi; quyền dữ liệu rõ | Người dùng, OpenAlex | Chưa chạy / — |
| E3 | Pilot và bằng chứng thật | Khoảng 40 bản hiệu chỉnh, 60 bản holdout có nhãn; 5–10 PDF có quyền | Báo nhóm mẫu, lỗi loại nhầm, recall chuyển V2; truy vết giá trị/nhận định về nguồn | Người đọc, Ollama | Chưa chạy / — |
| E4 | Quy mô và thời gian | Khoảng 17.000 record giả; lô inference nhỏ; hai lô thủ công/AI tương đương | Báo RAM, tốc độ, lỗi, thời gian người và giới hạn mẫu; mục tiêu giảm 25% là đề xuất | pytest, đo thời gian | Chưa chạy / — |

## Bản ghi cho từng lần chạy

- Ngày/giờ và người chạy:
- Nhánh/phiên bản code, Python, Playwright/browser, Windows, CPU/RAM, model/digest/prompt:
- Dataset và quyền sử dụng; protocol/phiên bản; phương pháp tạo nhãn tham chiếu:
- Tổng ca / đạt / không đạt / bị chặn / chưa chạy:
- Đường dẫn log, trace, screenshot, bản xuất và cách kiểm dữ liệu nhạy cảm:
- Những lỗi còn mở, cách tái hiện và tác động đến kết luận:
- Kết quả đối soát PRISMA, CSV, bằng chứng và P1–P5:
- Thời gian máy, thời gian người, tốc độ, lỗi loại nhầm, giới hạn mẫu:
- Quyết định của người dùng tại điểm dừng và phạm vi được phép thực hiện tiếp:

Mẫu SWT302 yêu cầu kiểm chéo độc lập theo protocol; người dùng vận hành một mình không thể tự gán mình là reviewer độc lập. Nếu chưa có người kiểm chéo, ghi điều kiện thiếu và đánh giá đường xuất nháp. Protocol riêng ghi rõ phương pháp và giới hạn thực tế.

Các ca ALCE, ARTEMIS, EVisRAG, FBV-KGQA là hồi quy riêng cho đề tài Museum Paper 1 khi phù hợp, với nhãn được người đọc xác nhận trước. Không suy kết quả mẫu nhỏ thành bảo đảm toàn tập. P1 ở 11 bài là không đạt và 12 là đạt điều kiện số lượng; các gate còn lại đánh giá độc lập.
