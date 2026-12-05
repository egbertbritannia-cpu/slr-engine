# Tham chiếu Classic Macintosh cho SLR Engine

**Trạng thái ngày 04/12/2026:** Đã kết nối Figma, đọc thiết kế và chạy baseline. Người dùng yêu cầu tiếp tục triển khai sau khi được thông báo giấy phép bộ kit chưa được xác nhận. Bản thực hiện dùng CSS và component tự viết, font hệ thống và không đóng gói asset, icon hoặc font của bộ kit. Quyền của các tài nguyên gốc vẫn chưa được xác nhận; không được coi việc triển khai này là xác minh giấy phép.

- File: [Classic Macintosh UI Kit (Community)](https://www.figma.com/design/y8KcpR2iHBOQtnAkCytrGj/Classic-Macintosh-UI-Kit--Community-?node-id=0-1); trang `0:1`.
- Tham chiếu là các node Figma được đọc bằng plugin Figma, không phải ảnh tổng quan. Ảnh render chi tiết có trong kết quả của plugin; ID dưới đây cho phép mở lại đúng node.
- Trang giới thiệu `233:9580` ghi © 2024 Brian Levy và nêu UI/icon thuộc Apple Inc. và Susan Kare; không thấy giấy phép trong trang này. Không suy luận quyền sao chép từ việc có thể đọc file.
- [Hướng dẫn Figma Community về bản quyền và giấy phép](https://help.figma.com/hc/en-us/articles/360042296374-Figma-Community-copyright-and-licensing) phân biệt tài nguyên miễn phí và trả phí. Chưa xác minh được loại hoặc license của chính bộ kit tại [trang Community gốc](https://www.figma.com/community/file/1392611044307310359).

| Thành phần | Node Figma / ảnh | Thông số đã đọc | Quyền và phương án |
|---|---|---|---|
| Cửa sổ, tiêu đề | `1:16`, `68:1844`, `225:20254`; ảnh chi tiết và context ở các node con | Tiêu đề 15 px, nền `#f3f3f3`, chữ đen 16 px ChiKareGo2 Medium; khung và viền đen. Node `1:6` có sọc đen ngang, nhãn nền trắng. | Chưa xác minh license của kit. Ứng dụng cần cửa sổ cố định; không thêm nút đóng/kéo giả. |
| Menu / điều hướng | `1:4`, `3:5912`; ảnh/context chi tiết ở node con | Mục menu chữ đen 16 px; padding trái 10 px, phải 7 px; line-height 14 px. | Ánh xạ tới 13 mục hiện có; cần xác minh quyền của kit trước phần phụ thuộc. |
| Nút, ô nhập, lựa chọn | `1:18`; ảnh/context chi tiết | Viền đen mảnh, nút nền trắng hoặc đen, ô nhập nền trắng; có trạng thái focus và disabled. | Ưu tiên widget native khi đáp ứng được; component v2 chỉ cho tương tác còn thiếu. |
| Màn hình ví dụ | `73:5016` (8-bit), `225:22416` (1-bit), `225:20254` (cửa sổ con) | Ảnh tổng thể; cửa sổ con có context chi tiết. | Dùng làm chuẩn bố cục; không giả lập Finder hay chức năng không tồn tại. |
| Nền / pattern | `1:22`; ảnh/context chi tiết | Màu xanh ngọc `#54b3b3`, trắng, đen và xám `#f3f3f3`. | Màu được ghi làm tham chiếu; không đưa biểu tượng Apple vào ứng dụng khi chưa rõ quyền. |
| Font | `73:8994`; ảnh/context chi tiết | ChiKareGo2 và FindersKeepers, tác giả Giles Booth. | Trang tác giả ghi Creative Commons Attribution cho [ChiKareGo2](https://www.pentacom.jp/pentacom/bitfontmaker2/gallery/?id=3780) và [FindersKeepers](https://www.pentacom.jp/pentacom/bitfontmaker2/gallery/?id=3809), nhưng chưa nêu rõ phiên bản trong thông tin đã đọc. Chưa kiểm glyph tiếng Việt, chưa tải hoặc đóng gói font. Hiện dùng font sans-serif của Streamlit và Arial/fallback hệ thống cho thành phần tự viết. |
| Biểu tượng | Nhóm Icons & symbols của file | Bộ kit chứa icon cổ điển; chi tiết bản quyền ghi trong Welcome. | Chưa xác minh quyền; không sao chép icon khi chưa xác nhận. |

Các bộ phận SLR như bảng sàng lọc, luồng quyết định, provenance và checkpoint không được bộ kit định nghĩa như màn hình sản phẩm; phải thiết kế theo chức năng thật của ứng dụng, không thêm số liệu mẫu vào trạng thái thực.

## Ánh xạ vào ứng dụng hiện tại

Giao diện hiện dùng Streamlit với 13 mục trong `src/slr_engine/ui/app.py`; các form sàng lọc, PDF, bằng chứng, snowball, kiểm chéo và tổng hợp nằm trong `src/slr_engine/ui/panels.py`.

| Nhóm màn hình | Thành phần cần đối chiếu |
|---|---|
| Tổng quan, Protocol | Khung, điều hướng, trường nhập, lựa chọn và thông báo. |
| Tìm và nhập bài, V1 | Danh sách, nút nhập, lỗi, quyết định và duyệt theo lô. |
| V2, Snowballing, Bằng chứng | Vùng đọc PDF/text, cuộn, lựa chọn seed, bảng bằng chứng và trạng thái thiếu. |
| Kiểm chéo, Đóng góp nhóm | Danh sách bất đồng, phân xử và nhập/xuất file. |
| Tổng hợp, Kiểm định, Tác vụ, Xuất | Nguồn, checkpoint, trạng thái job, cảnh báo gate và xuất nháp/chính thức. |

## Baseline trước đổi giao diện

- 04/12/2026: `pytest tests` với Chromium, dữ liệu và service giả: **24 đạt, 1 cảnh báo**, không có test thất bại.
- Báo cáo máy đọc: `artifacts/test-runs/mac-baseline-42ede34bf2cb4b4e90c7d0430709b9f9/baseline.xml`.
- Cảnh báo pytest-playwright về fixture session; baseline không chứng minh nghiệm thu toàn bộ MVP hay đóng các giới hạn trong `docs/acceptance/2026-12-04-synthetic-acceptance-report.md`.
