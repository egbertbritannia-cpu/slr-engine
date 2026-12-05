# Nghiệm thu tích hợp prototype chính thức

Bắt đầu: 05/12/2026; hoàn tất: 06/12/2026, Asia/Saigon. Nhánh: `feat/official-prototype`. Kiểm thử, review độc lập và startup bản đóng gói đã qua.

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
- Suite đầy đủ trên snapshot `e43bb88`: `D:/project/slr-engine/.venv/Scripts/python.exe -u -m pytest tests -q --maxfail=1` — **84 passed, 1 deselected, 2 warnings**, 144,32 giây. Trong đó 19 E2E, 65 unit/integration. Hai cảnh báo thuộc fixture pytest/plugin và quyền ghi cache của môi trường kiểm thử, không phải lỗi ứng dụng.
- E2E bao gồm hành trình RQ qua thu thập nguồn giả lập, V1, PDF/V2, trích xuất và xuất ZIP; RAG chạy qua worker; graph đề xuất → duyệt → thu hồi → sửa quan hệ, kiểm tra đúng tên người duyệt và lịch sử trong SQLite. Bộ chọn graph được đưa vào vùng nhìn và lọc/chọn rõ thay cho giả định về phím End của combobox; cả thao tác lưu và sửa được gửi nguyên tử trong một form.
- Protocol có cùng RQ được phân biệt bằng mã revision ngắn trong menu, không gán số phiên bản giả từ dữ liệu demo.
- `test_official_assets_are_packaged` kiểm tra thật ZIP chứa hai TTF, notice, CSS và `.streamlit/config.toml`. Kiểm tra từ ZIP giải nén: startup, tạo dự án và font offline đều qua; dùng kho tạm riêng và Python đã có phụ thuộc.
- Kiểm tra trực tiếp trợ giúp tiêu đề bằng bàn phím Enter: mở/đóng được; ảnh `keyboard-help.png`. Bộ ảnh tổng hợp: `screen-contact-sheet.png`.
- 14 ảnh thực tế: `artifacts/test-runs/20261205/prototype-integration/SCR-00.png` đến `SCR-13.png`, cùng `render-report.json`. Khi chụp native scrollbar, bỏ cờ headless `--hide-scrollbars` để không che thanh cuộn của trình duyệt.

## Khác biệt được ghi rõ

- Native Streamlit dataframe và một số widget giữ khả năng sắp xếp, chỉnh sửa, upload/download và bàn phím. Font/chi tiết canvas của dataframe, độ dày một số viền và affordance native chưa giống từng pixel với HTML mẫu.
- Thanh cuộn là thanh thực của nội dung: tay kéo có chiều dài tỷ lệ và thanh ngang xuất hiện khi có tràn, khác tay kéo cố định/khung thanh ngang luôn hiện trong bản demo. Không thêm thanh cuộn trang trí.
- Các phần AI, retrieval, graph và đánh giá có trong sản phẩm vẫn được giữ dù prototype chưa mô tả hết. Giá trị, người dùng, số paper và cảnh báo theo dữ liệu thật, nên ảnh nghiệm thu có nội dung khác demo.
- Nội dung JSON của bản xuất nằm trong vùng mở rộng riêng; gom các điều kiện chưa đạt thành một thông báo và danh sách chi tiết để giữ thao tác xuất ổn định.

## Giới hạn

Đây là kiểm chứng tích hợp UI bằng dữ liệu tổng hợp; không xác nhận chất lượng AI trên dữ liệu nghiên cứu thật, không chạy API trả phí hoặc xóa/chuyển đổi kho người dùng. Chưa merge main, push hoặc phát hành. Font ChiKareGo2/FindersKeepers gốc của Giles Booth; derivative SLR và thông báo quyền nằm cùng package trong `ui/mac/fonts/`.

## Kết quả bàn giao

- Sau sửa review, snapshot mã sản phẩm `b6fbdbf`: cùng lệnh pytest ở trên — **87 passed, 1 deselected, 2 warnings**, 152,71 giây. Live test không chạy.
- Ba phát hiện Important đã được tái hiện RED rồi sửa GREEN: Enter không gửi nhầm quyết định graph; chọn lại dự án giữ protocol/form; nội dung model/paper hiển thị nguyên văn và không tải ảnh Markdown. Xem `2026-12-05-official-prototype-review.md`. Không có Critical hoặc mục reviewer từ chối đánh giá; không gọi review lần hai.
- Góp ý nhỏ còn lại: đọc protocol đầy đủ của mọi dự án trên mỗi rerun có thể chậm khi số dự án tăng; tối ưu truy vấn metadata được để lại.
- Gói nguồn bàn giao: `slr-engine-0.1.0-prototype.2.zip`, kèm SHA256. Gói gồm nguồn, font/notice, cấu hình Streamlit, hướng dẫn, spec, plan và hai báo cáo nghiệm thu. Chạy `scripts/setup.ps1`, rồi `scripts/start.ps1` theo README; không bao gồm môi trường Python hoặc dữ liệu người dùng. Bản `.1` là gói kiểm tra nội bộ trước khi chốt tài liệu, không phải gói bàn giao.
- Ảnh cuối của 14 màn đã chụp lại sau sửa review. Gói bằng chứng gồm ảnh, log kiểm thử, ledger và review diff; không chứa kho dữ liệu người dùng.
- Main chưa merge; không push hoặc phát hành. Kiểm thử xanh không tự động phê duyệt tích hợp nhánh.
