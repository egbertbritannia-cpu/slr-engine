# Báo cáo nghiệm thu SLR Engine bằng dữ liệu tổng hợp

**Ngày:** 04/12/2026, giờ Việt Nam

**Phạm vi:** worktree `slr-test-tooling`, với các thay đổi đang làm dở được sao chép từ workspace gốc; chưa commit và chưa gộp về nhánh chính.
**Kết luận:** Các kịch bản tổng hợp bên dưới đạt trong lần chạy cuối. **Chưa đủ cơ sở nghiệm thu toàn bộ MVP hoặc phát hành:** còn thiếu thử nghiệm dữ liệu thực, cài đặt trên máy Windows đích, một số luồng và lỗi đường dẫn dài.

## Kết quả chạy cuối

- 24 ca đạt, 0 thất bại, 0 lỗi, 0 bỏ qua; thời gian 71,85 giây. Có một cảnh báo tương thích tương lai từ tổ hợp pytest/pytest-playwright; chưa được xử lý trong lượt này.
- Bằng chứng máy đọc: `artifacts/test-runs/acceptance-final-24.xml`. Kiểm thử tạo dữ liệu SQLite, PDF và tác vụ tổng hợp trong thư mục tạm riêng; không sử dụng dữ liệu nghiên cứu thật.
- Python 3.11.16, pytest 9.2.0, Playwright 1.65.3, pytest-playwright 0.10.0, Chromium build 1255; Windows được Python báo `Windows-10-10.0.26340-SP0`, 8 CPU logic. Chưa ghi được model CPU và RAM.
- Ca Chromium tải file được chạy ngoài sandbox sau khi sandbox hủy download; OpenAlex/Ollama đều giả lập, không gọi dịch vụ thật. Trace và log là dữ liệu giả nhưng vẫn cần kiểm trước khi chia sẻ.

## Ma trận kết quả

| Phần | Đã xác minh ở mức tổng hợp | Giới hạn |
|---|---|---|
| Dự án / protocol | Tạo dự án, mở lại; protocol có phiên bản; kiểm định nguồn cũ khi có thay đổi. | Chưa thử toàn bộ quy tắc nhập protocol hay cài bản phát hành trên máy mới. |
| Tìm / nhập / khử trùng | Nhập CSV, RIS, BibTeX; gộp bản trùng, phát hiện DOI mâu thuẫn; giả lập OpenAlex thành công và 429. | Chưa thử OpenAlex thật, các lỗi mạng khác và đầy đủ phân trang. |
| V1 / pilot | Thiếu abstract và trích dẫn sai đưa về Unsure; khóa nhãn pilot trước suy luận, duyệt pilot trước lượt lớn với model giả. | Chưa đo chất lượng model thật trên holdout có nhãn. |
| V2 / PDF | Duyệt theo trang, từ chối PDF hỏng cho INCLUDE; PDF mới làm quyết định cũ cần duyệt lại kể cả khi timestamp bằng nhau. | Chưa kiểm mọi dạng PDF hoặc OCR; OCR ngoài phạm vi MVP. |
| Snowball | Chọn seed đã duyệt, nhập một lượt backward từ BibTeX và đối chiếu đếm. | Chưa kiểm kết nối OpenAlex citation thật, forward hay mọi tình huống phân trang. |
| Evidence | Lưu bằng chứng có nguồn theo trang, từ chối trích dẫn bịa; GUI xuất được giá trị đã lưu. | Giá trị giả không chứng minh độ chính xác trích xuất AI trên paper thật. |
| Kiểm chéo / đóng góp | Phiếu V1 mù, từ chối tự kiểm, nhập bất đồng và phân xử; nhập hai gói giả trùng bài và nhãn khác nhau. | Reviewer giả chỉ kiểm chức năng. Chưa có kiểm chéo độc lập thật; chưa nghiệm thu toàn bộ hợp nhất nhóm. |
| Tổng hợp / xuất | Lưu nhận định với liên kết ủng hộ và phản chứng; đối chiếu PRISMA kịch bản mẫu, P1 ở 11/12 và biên P2–P5; xuất nháp, lặp snapshot và chặn xuất chính thức thiếu điều kiện. | Chưa kiểm đường xuất chính thức khi tất cả điều kiện đạt hoặc chất lượng tổng hợp AI thật. |
| Giao diện | Chromium tạo dự án, reload, mở các mục, duyệt V1/V2, tải PDF giả, lưu một trường bằng chứng và tải ZIP nháp; ZIP có evidence, PRISMA, manifest và danh sách bài. | Chưa thực hiện toàn bộ quy trình qua UI; các phần còn lại chủ yếu được kiểm bằng API Python. |
| Dừng / khôi phục | Dừng tiến trình worker giả sau khi handler lưu kết quả, khởi động lại và xử lý tiếp không tạo bản ghi trùng; backup/restore SQLite và PDF với đường dẫn tiếng Việt có dấu, khoảng trắng. | Handler phục hồi là handler thử riêng, chưa chứng minh mọi handler nghiên cứu thực và mọi ranh giới ngắt. |
| Quy mô | Nhập và tạo hàng đợi 17.000 bản ghi giả; lần chạy cuối ghi 10,133 giây nhập, 1,157 giây tạo queue. | Đầu vào dùng tên/DOI tổng hợp thuận lợi; không đo RAM, inference, các mẫu trùng phức tạp hoặc thời gian người dùng. Không suy rộng thành hiệu năng thực tế. |

## Lỗi và điều chỉnh đã thực hiện

1. Sửa nhập BibTeX để dùng API của `bibtexparser` 2.x; khai báo yêu cầu phiên bản `>=2,<3`. Ca nhập BibTeX và snowball đã chạy lại thành công.
2. Sửa đánh dấu điểm kiểm định khi thay đổi và kiểm định có timestamp bằng nhau: xử lý theo hướng an toàn, xem là cần rà lại. Trường hợp hai thao tác khác nhau trùng timestamp có thể dẫn tới yêu cầu rà lại thừa.
3. Lưu căn cứ PDF của quyết định V2 UNAVAILABLE và so sánh tài liệu hiện hành; ca PDF mới trùng timestamp đã được tái hiện lỗi và chạy lại thành công sau sửa.
4. Tắt thống kê sử dụng Streamlit trong tiến trình UI thử, giúp không phụ thuộc quyền ghi thư mục người dùng thật. Chỉnh ca tự động chờ bằng chứng được lưu trước khi chuyển màn hình.

## Điều kiện chưa đạt hoặc chưa có bằng chứng

- **Đường dẫn quá dài trên Windows:** khi thư mục dữ liệu thử nằm rất sâu trong worktree, nhập nguồn thất bại với `WinError 206`. Các lần thành công sử dụng thư mục tạm ngắn hơn. Chưa có bản sửa tổng quát cho đường dẫn dài; cần xử lý hoặc công bố giới hạn cài đặt.
- **Dữ liệu thật:** người dùng cho biết chưa có tập nhãn và PDF, nên chưa kiểm khoảng 40 bài hiệu chỉnh, 60 bài holdout, 5–10 PDF thật, các ca Museum hoặc recall/loại nhầm của model.
- **Thời gian nghiên cứu:** chưa có so sánh hai lô thủ công và AI tương đương; chưa chứng minh mục tiêu giảm 25% thời gian thao tác.
- **Máy đích và phát hành:** chưa thử cài đặt sạch trên máy Windows đích, chưa kiểm trọn bộ gói phát hành hay deploy. Chưa kiểm dữ liệu thật với Ollama hoặc OpenAlex.
- **Nghiệp vụ còn thiếu:** chưa chứng minh toàn bộ nhánh V2, trích xuất/critic/tổng hợp AI, OpenAlex và snowball forward có phân trang, nghiệm thu gói chính thức đạt tất cả gate, khả năng khôi phục của từng handler, và tính độc lập của reviewer thật.

Không có GitHub issue, release hoặc hành động deploy trong lượt nghiệm thu. Người dùng có thể xem kết quả, sau đó quyết định việc sửa các mục còn mở và chuẩn bị dữ liệu thật.
