# Kiểm tra giao diện Classic Macintosh — dữ liệu tổng hợp

Ngày 04/12/2026. Đối chiếu node và nguồn: [classic-mac-reference.md](../design/classic-mac-reference.md). Mã đang ở worktree `slr-test-tooling`, gồm các thay đổi chưa commit; không có mã nguồn hay dữ liệu thật được phát hành.

## Phạm vi đã thực hiện

- Vỏ cửa sổ cố định, nền xanh, đường viền, thanh tiêu đề sọc và theme áp dụng chung cho mọi màn hình. Menu tự viết bằng Streamlit Components v2; dùng textContent và trạng thái component để chuyển giai đoạn.
- Tiếp tục dùng form và xử lý Streamlit/Python hiện có, không đổi dữ liệu, cổng chất lượng hoặc quyết định nghiên cứu. Không dựng các nút đóng/kéo cửa sổ giả.
- Không đóng gói icon, hình hoặc font từ kit. Font là font hệ thống/sans-serif để hiển thị tiếng Việt; vì vậy typography và một số widget native không giống hoàn toàn mẫu Figma. Đặc biệt button/upload, bảng và trạng thái native vẫn có hình thức của Streamlit.

## Kết quả kiểm tra

Lượt hồi quy sau sửa focus: **27 đạt, 2 cảnh báo, 86,47 giây**; báo cáo `artifacts/test-runs/mac-regression-8976463c72834be99e0c7b2b86f9e309/results.xml`. Hai cảnh báo liên quan fixture pytest-playwright và định dạng thuộc tính JUnit, không phải test thất bại.

| Nội dung | Kết quả và giới hạn |
|---|---|
| Mở 13 mục | Đạt: Tổng quan, Protocol, Tìm và nhập bài, V1, V2, Snowballing, Bằng chứng, Kiểm chéo, Đóng góp nhóm, Tổng hợp, Kiểm định, Tác vụ và Xuất hồ sơ đều mở bằng Enter/Space trong test với dữ liệu giả, không có exception. |
| Focus điều hướng | Đạt trong Chromium: focus còn trên mục đã chọn sau rerun, mục hiện tại có `aria-current`. |
| Nội dung không tin cậy | Đạt ca tên dự án có tiếng Việt và chuỗi `<script>`: tên hiện dưới dạng văn bản, không có dialog thực thi. |
| Hành trình | Test trình duyệt đã đi qua lưu quyết định V1, nhập PDF, duyệt V2, lưu bằng chứng và tải ZIP nháp; kiểm dữ liệu đã lưu và các file trong ZIP. Các test tích hợp kiểm protocol, pilot, thiếu abstract/PDF, provenance, checkpoint, backup/restore, xuất chính thức bị chặn, khôi phục worker và dịch vụ giả. Không thay thế nghiệm thu với bài báo thật. |
| Kích thước | Có ảnh 1366×768; test ở viewport 512×384 CSS pixel (xấp xỉ vùng CSS khi cửa sổ 1024 px phóng to 200%). Chưa kiểm tra thao tác phóng to 200% thực tế bằng trình duyệt, hoặc toàn bộ form dài ở các viewport. Sidebar tự thu khi mở mới ở viewport hẹp. |
| Package | Đã build wheel offline bằng `pip wheel --no-deps --no-build-isolation --no-cache-dir`; đã kiểm tra stylesheet nằm trong wheel. Chưa chạy app sau khi cài wheel trên một máy Windows khác; `.streamlit/config.toml` được đọc từ thư mục khởi chạy dự án. |
| Bản quyền | Font/icon của kit chưa được đóng gói; giấy phép của bộ kit gốc và font vẫn chưa được xác minh đầy đủ. |

## Ảnh đối chiếu

Ảnh chụp do Chromium tạo sau khi màn hình tải xong, trong `artifacts/test-runs/mac-screens-907bdf62563348adac6d0aa6783d4359/`: `overview-1366.png`, `protocol-1366.png`, `v1-1366.png`, `v2-1366.png`, `evidence-1366.png`, `export-1366.png` và `overview-512-css-px.png`. Ảnh dùng dữ liệu tổng hợp. Đã xem các ảnh Tổng quan, Protocol, V1, V2, Bằng chứng, Xuất và viewport hẹp; khung, nền và menu gợi lại mẫu, nhưng font pixel, các icon và kiểu controls chưa trùng mẫu.

## Chưa nghiệm thu đầy đủ

- Không có bộ bài báo thật và nhãn tham chiếu để đo hiệu quả hoặc độ chính xác của SLR.
- Chưa xác minh font/asset của Figma để đưa vào ứng dụng, chưa đối chiếu pixel chính xác từng widget, và chưa rà soát toàn bộ trạng thái lỗi bằng ảnh.
- Chưa kiểm thử gói cài trên máy đích, zoom trình duyệt thật 200%, hay mọi trường hợp đường dẫn Windows dài. Giới hạn cũ vẫn theo `docs/acceptance/2026-12-04-synthetic-acceptance-report.md`.
- Kiểm thử tổng hợp không tự chứng nhận chất lượng nghiên cứu hoặc xác nhận UI đã đạt toàn bộ tiêu chí nghiệm thu.
