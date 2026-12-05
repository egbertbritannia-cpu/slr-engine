# SLR Engine

Giao diện gồm 14 màn chính thức theo prototype Macintosh. Thanh header **Dự án** dùng để tạo/chọn dự án; menu **Protocol** chọn bản đã duyệt hoặc mở màn thiết lập. Thanh bên chuyển giữa các giai đoạn nghiên cứu. Hãy lưu form trước khi chuyển dự án/protocol: nội dung chưa lưu và bản tải xuống đang chuẩn bị sẽ được xóa khỏi phiên để tránh dùng nhầm ngữ cảnh; dữ liệu đã lưu trong kho vẫn giữ nguyên.

Font pixel tiếng Việt, pattern và theme được đóng gói offline. Vùng nội dung cuộn độc lập, có thể thao tác bằng bàn phím. Xem [nghiệm thu tích hợp prototype](docs/acceptance/2026-12-05-official-prototype-integration.md) về phạm vi kiểm chứng và các chi tiết native widget còn khác mẫu.

Ứng dụng SLR chạy cục bộ trên Windows, dùng một giao diện Classic và một kho dữ liệu. Mã nguồn hiện hành nằm trong repo chính, được nhóm theo giai đoạn nghiên cứu trong `workflows/` và công cụ AI trong `ai/`. Xem [biên bản tổ chức thư mục](docs/maintenance/2026-12-05-repository-reorganization.md) và [biên bản refactor trước đó](docs/maintenance/2026-12-05-refactor.md).

Trong PowerShell tại thư mục dự án, chạy:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

Ứng dụng sử dụng môi trường Python `.venv` và lưu dữ liệu ở `%USERPROFILE%\SLR-Engine`. Có thể đặt biến môi trường `SLR_ENGINE_DATA` thành thư mục dữ liệu khác trước khi chạy.

Để tìm nhiều trang OpenAlex, đặt `OPENALEX_API_KEY` trong môi trường PowerShell trước khi khởi chạy. Tài liệu OpenAlex cho biết cursor qua trang đầu cần API key; thông tin quota và giá cần kiểm tra tại [hướng dẫn xác thực OpenAlex](https://help.openalex.org/api/authentication/). Khóa được gửi trong header, không được ghi vào protocol hay nhật ký. Khi có khóa, mỗi lượt gọi được kiểm tra quota qua endpoint rate-limit trước khi gửi; mặc định mức sử dụng hằng ngày tối đa là 1 USD theo số liệu OpenAlex, có thể đổi bằng `OPENALEX_DAILY_BUDGET_USD`. Đây là hạn mức sử dụng API metadata, không phải bảo đảm không phát sinh phí trên tài khoản có cấu hình trả phí.

Mã đã viết bao gồm lập và duyệt protocol, nhập dữ liệu và tìm OpenAlex có phân trang, khử trùng, pilot và sàng lọc V1/V2, lưu PDF, snowballing, trích xuất và kiểm chéo bằng chứng, tổng hợp theo RQ, snapshot, PRISMA và xuất hồ sơ. Có màn hình ghi nhận kiểm định từng giai đoạn và hàng đợi xử lý chạy riêng. Gói đóng góp bằng file dành cho trường hợp cần gộp kết quả; không cần tài khoản nhóm.

Khi nghiên cứu một mình, chọn protocol **Tùy chỉnh** và khai báo trung thực cách kiểm chéo. Mẫu **SWT302 W7** giữ yêu cầu của môn học về thành viên, nguồn và kiểm chéo; nếu thiếu điều kiện, hồ sơ chỉ có thể xuất ở dạng nháp.

Lượt tìm hoặc nhập có thể được đánh dấu thăm dò; các nguồn đó không tự trở thành dữ liệu chính thức. Với pilot mới, ghi và khóa nhãn tham chiếu cho toàn bộ mẫu trước khi chạy model. Người dùng vẫn cần xem và duyệt kết quả ở từng giai đoạn.

Gợi ý tổng hợp AI được tạo theo từng lô tối đa tám paper. Có thể chọn các gợi ý để AI so sánh giữa các lô; người dùng cần kiểm tra bằng chứng và các kết quả trái chiều trước khi duyệt nhận định.

Chạy `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1` để cài phụ thuộc trước lần chạy đầu. Cấu hình, sao lưu và phục hồi được mô tả tại [hướng dẫn Windows](docs/guides/windows-install.md). [Biên bản ai.16](docs/acceptance/2026-12-05-ai11-acceptance.md) ghi rõ phạm vi kiểm thử và giới hạn chất lượng AI trên dữ liệu thật.

`src/` là mã sản phẩm; `tests/` là bộ kiểm thử; `scripts/` chỉ chứa công cụ cài, chạy và đóng gói. Script dùng một lần của lượt nghiệm thu ngày 05/12 được lưu trong `artifacts/test-runs/20261205/acceptance-scripts.zip` để tra cứu, không đóng kèm bản cài. SLR Engine không cần thư mục mã LitLens cũ.

Giới hạn nghiệm thu, chất lượng AI chưa đo trên holdout thật và yêu cầu duyệt nguồn được ghi trong [biên bản nghiệm thu](docs/acceptance/2026-12-05-ai11-acceptance.md).

Xem [cấu trúc thư mục](docs/architecture/repository-structure.md). [Chỉ mục tài liệu](docs/README.md) chỉ có trong repo.
