# Nghiệm thu tích hợp prototype chính thức

Ngày: 05/12/2026, Asia/Saigon. Nhánh: `feat/official-prototype`. Trạng thái: đang hoàn tất nghiệm thu toàn bộ và rà soát; các kết quả bên dưới chỉ ghi bước đã chạy.

## Phạm vi

14 màn SCR-00..SCR-13 trên Streamlit, dùng workflow/SQLite/worker hiện hành. Header tạo/chọn dự án và protocol, sidebar giai đoạn, font pixel tiếng Việt offline, pattern, ghi chú và thanh cuộn native đã được tích hợp. Không sử dụng HTML demo như giao diện nghiệp vụ, không ghi dữ liệu mẫu vào kho người dùng.

Nguồn mẫu: project Stitch `13874536186558676387`, bản export `slr-engine-official-prototype-2026-12-05` đã đối chiếu 14 tài nguyên chính thức. Thiết kế và kế hoạch ở `docs/superpowers/specs/2026-12-05-official-prototype-integration-design.md` và `docs/superpowers/plans/2026-12-05-official-prototype-integration.md`.

## Bằng chứng hiện có

- Môi trường: Windows, Python 3.11, Streamlit 1.68.0, Chromium qua Playwright. Kho test nằm trong thư mục tạm được đánh dấu `.slr-test-isolated`, dịch vụ mạng/model dùng fixture tổng hợp.
- Baseline nghiệp vụ: 51 integration test qua; một live test không chạy theo cấu hình.
- Theme/tài nguyên, ngữ cảnh menu, 14 màn, script trong tiêu đề, dữ liệu tiếng Việt dài, bàn phím và kiểm tra khung 1440×1000, 1280×800, 1024×768: 22 kiểm tra qua ở bước Task 4.
- Menu từ chối ID dự án/protocol không thuộc ngữ cảnh; replay event không mở lặp dialog. Tạo dự án được kiểm tra lưu/mở lại và không sinh hai bản ghi khi rerun.
- Chuyển ngữ cảnh có cảnh báo lưu trước; reset trạng thái widget/upload/download chưa lưu, giữ nguyên dữ liệu SQLite. Test dùng hai dự án và protocol riêng biệt.
- Thay đổi nguồn sau kiểm định tạo ghi chú “Cần xem lại”; xuất hồ sơ chính thức bị chặn khi readiness chưa đạt.
- 14 ảnh thực tế: `artifacts/test-runs/20261205/prototype-integration/SCR-00.png` đến `SCR-13.png`, cùng `render-report.json`. Khi chụp native scrollbar, bỏ cờ headless `--hide-scrollbars` để không che thanh cuộn của trình duyệt.

## Khác biệt được ghi rõ

- Native Streamlit dataframe và một số widget giữ khả năng sắp xếp, chỉnh sửa, upload/download và bàn phím. Font/chi tiết canvas của dataframe, độ dày một số viền và affordance native chưa giống từng pixel với HTML mẫu.
- Thanh cuộn là thanh thực của nội dung: tay kéo có chiều dài tỷ lệ và thanh ngang xuất hiện khi có tràn, khác tay kéo cố định/khung thanh ngang luôn hiện trong bản demo. Không thêm thanh cuộn trang trí.
- Các phần AI, retrieval, graph và đánh giá có trong sản phẩm vẫn được giữ dù prototype chưa mô tả hết. Giá trị, người dùng, số paper và cảnh báo theo dữ liệu thật, nên ảnh nghiệm thu có nội dung khác demo.
- Nội dung JSON của bản xuất nằm trong vùng mở rộng riêng; gom các điều kiện chưa đạt thành một thông báo và danh sách chi tiết để giữ thao tác xuất ổn định.

## Giới hạn

Đây là kiểm chứng tích hợp UI bằng dữ liệu tổng hợp; không xác nhận chất lượng AI trên dữ liệu nghiên cứu thật, không chạy API trả phí hoặc xóa/chuyển đổi kho người dùng. Chưa merge main, push hoặc phát hành. Font ChiKareGo2/FindersKeepers gốc của Giles Booth; derivative SLR và thông báo quyền nằm cùng package trong `ui/mac/fonts/`.

Kết quả suite đầy đủ, kiểm tra gói ZIP, startup từ bản giải nén và rà soát độc lập sẽ được bổ sung sau khi thực hiện xong.
