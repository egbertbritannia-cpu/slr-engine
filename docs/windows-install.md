# Cài và vận hành trên Windows

1. Giải nén gói vào một thư mục có quyền ghi và cài Python 3.11 trở lên.
2. Cài Ollama và tải model có khả năng xuất JSON theo cấu hình nghiên cứu. Lưu model ở ổ có đủ dung lượng.
3. Mở PowerShell tại thư mục giải nén. Chạy `./scripts/setup.ps1`, sau đó `./scripts/start.ps1`.
4. Mở địa chỉ localhost Streamlit hiển thị trong PowerShell. Worker chạy cùng ứng dụng và đóng khi lệnh khởi chạy kết thúc.

Mặc định dữ liệu lưu tại `%USERPROFILE%\SLR-Engine`. Đặt `SLR_ENGINE_DATA` trước khi khởi chạy để chuyển thư mục. Đặt `SLR_PYTHON` thành đường dẫn python.exe nếu máy không có Python launcher. Nếu cần tìm nhiều trang OpenAlex, đặt `OPENALEX_API_KEY` trong môi trường khởi chạy theo hướng dẫn OpenAlex. Không đưa khóa vào protocol, file xuất hoặc mã nguồn.

## Bắt đầu một nghiên cứu

1. Tạo dự án và vào **Protocol**. Khi làm độc lập, chọn **Tùy chỉnh**, điền RQ, nguồn, truy vấn, tiêu chí chọn/loại và cấu hình kiểm chéo phù hợp rồi duyệt protocol.
2. Trong **Tìm và nhập bài**, tìm OpenAlex hoặc nhập CSV, RIS, BibTeX; ghi nguồn và truy vấn. Đánh dấu lượt thăm dò nếu chưa muốn đưa kết quả vào hồ sơ chính thức. Xử lý các bản ghi lỗi và ứng viên trùng.
3. Trong **Sàng lọc V1**, chốt tập đầu vào. Tạo pilot, tải phiếu hoặc ghi nhãn tham chiếu, khóa nhãn rồi chạy model. Pilot có thể dùng tập thăm dò; lượt đầy đủ dùng tập chính thức và gắn với pilot đã duyệt cùng protocol, model, prompt và cấu hình. Xem xét phạm vi của mẫu pilot trước khi áp dụng cho tập khác. Duyệt theo lô các đề xuất rõ và xử lý riêng các bài còn phân vân.
4. Trong **Toàn văn V2**, đính kèm PDF hoặc lấy bản mở được cung cấp; xem bằng chứng và tự quyết định từng bài. Nếu thực hiện snowballing, chọn seed đã nhận và tìm theo hai hướng, rồi đưa bài mới qua các bước sàng lọc.
5. Trong **Bằng chứng**, trích xuất thử trên một số bài, duyệt giá trị và vị trí nguồn rồi tiếp tục các bài còn lại. Trong **Kiểm chéo**, dùng phiếu cho người đánh giá độc lập nếu protocol yêu cầu, nhập kết quả và phân xử bất đồng.
6. Tạo snapshot ở **Xuất hồ sơ**, dùng snapshot để gợi ý **Tổng hợp**, kiểm tra phản chứng và tự duyệt nhận định. Ghi kết quả kiểm định ở mục **Kiểm định** sau các giai đoạn. Tạo snapshot mới sau khi chỉnh sửa rồi xuất nháp hoặc xuất chính thức khi các điều kiện của protocol đã đạt.

Tác vụ dài hiển thị ở **Tác vụ**; các lượt tìm, sàng lọc, trích xuất và tổng hợp có nút tạm dừng hoặc tiếp tục. Dữ liệu đã lưu được giữ khi đóng ứng dụng. Nếu đóng lệnh khởi chạy, worker cũng dừng và sẽ tiếp tục các tác vụ còn chờ khi khởi chạy lại.

Khi PDF không có lớp chữ hoặc bộ đọc gặp lỗi, mở PDF đã lưu và dùng **Nhập văn bản trang thủ công** để chép phần cần dẫn, ghi số trang và xác nhận. Ứng dụng giữ nguồn và người chép; văn bản này phải được người nghiên cứu đối chiếu với PDF. Trang chưa có văn bản không được AI đọc tự động. Sau khi tạo phiên bản tài liệu mới, các quyết định và bằng chứng dựa trên phiên bản PDF trước cần được duyệt lại.

Nếu sau này cần gộp đóng góp của người khác, chia sẻ protocol bằng file JSON tại mục **Protocol**. Người nhận đọc nội dung rồi duyệt bản nhập; hệ thống kiểm tra hash để các gói đóng góp dùng cùng nội dung protocol. Gói đóng góp không bao gồm PDF; người gộp cần có đúng PDF gốc để đối chiếu bằng chứng khi duyệt dữ liệu nhập.

Trong hồ sơ, số bài đã đọc toàn văn được tính từ quyết định V2 nhận hoặc loại còn hiện hành; chỉ lưu PDF chưa đủ để tính là đã đọc. Với mẫu SWT302, `03_final_included.csv` chứa các dòng đã đọc và quyết định nhận/loại theo mẫu môn học. Với protocol tùy chỉnh, file đó chứa các bài được nhận; danh sách đầy đủ các quyết định sau đọc nằm trong `audit/03_fulltext_screened.csv`.

Mỗi nguồn nhập mới lưu hash của tệp gốc. Khi tạo snapshot, ứng dụng kiểm tra tệp nguồn và PDF; nếu tệp bị thiếu hoặc thay đổi, hồ sơ chính thức bị chặn. Với dữ liệu cũ chưa có hash nguồn, chỉ xác nhận tại **Tìm và nhập bài → Tệp nguồn và hash** khi có SHA-256 của tệp gốc được lưu độc lập để đối chiếu. Snapshot cũ chưa có thông tin kiểm tra cần được tạo lại sau khi xử lý nguồn.

Để sao lưu, đóng ứng dụng sau khi các tác vụ đã dừng rồi chạy:

```powershell
.\.venv\Scripts\python.exe -m slr_engine.core.backup backup "$env:USERPROFILE\SLR-Engine" "D:\SLR-backup.zip"
```

Khôi phục vào thư mục mới và đặt `SLR_ENGINE_DATA` trỏ đến đó:

```powershell
.\.venv\Scripts\python.exe -m slr_engine.core.backup restore "D:\SLR-backup.zip" "D:\SLR-restored"
$env:SLR_ENGINE_DATA = "D:\SLR-restored"
.\scripts\start.ps1
```

Trước khi nâng cấp, sao lưu dữ liệu và giữ gói ứng dụng cũ. Giải nén bản mới vào thư mục riêng, chạy setup và dùng thư mục dữ liệu đã sao lưu. Nếu phục hồi bản cũ, khôi phục cả bản sao dữ liệu tương ứng. Mỗi lần xuất cần kiểm tra manifest, nguồn và các điều kiện báo cáo.
