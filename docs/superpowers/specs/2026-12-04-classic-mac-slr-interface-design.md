# Thiết kế giao diện Classic Macintosh cho SLR Engine

**Trạng thái:** Người dùng duyệt ngày 04/12/2026.
**Tham chiếu:** [Classic Macintosh UI Kit trên Figma](https://www.figma.com/design/y8KcpR2iHBOQtnAkCytrGj/Classic-Macintosh-UI-Kit--Community-?node-id=0-1); `docs/superpowers/specs/2026-12-04-slr-engine-mvp-design.md`; `docs/acceptance/2026-12-04-synthetic-acceptance-report.md`.

## Mục tiêu

Đưa phong cách Classic Macintosh của bộ UI kit vào ứng dụng SLR Engine đang chạy cục bộ trên Windows, cho một người vận hành nghiên cứu. Người dùng chọn bám sát mẫu cổ điển, giữ các khung cửa sổ **cố định**, không kéo thả hoặc chồng cửa sổ, và chọn giữ Streamlit với các thành phần giao diện tùy chỉnh.

Giao diện phải phục vụ công việc nghiên cứu hàng ngày: người dùng đọc tiêu đề, abstract và PDF, đưa ra quyết định, tạm dừng kiểm định từng giai đoạn, xem lỗi và tiếp tục công việc. Tính cổ điển không được làm mất nhãn, nội dung tiếng Việt, bằng chứng, lịch sử quyết định hoặc trạng thái xử lý.

## Cách tiếp cận

1. **Streamlit theme và CSS:** ít thay đổi hơn nhưng khó thể hiện trung thực các nút, khung và thanh điều hướng đặc trưng. Không được chọn làm giải pháp duy nhất.
2. **Streamlit cùng thành phần tùy chỉnh:** tái sử dụng phần xử lý và widget phù hợp, thay các phần cần độ trung thực cao bằng thành phần có thể tương tác. **Người dùng chọn cách này.** Sử dụng native widget khi nó đáp ứng được thiết kế và hành vi; component v2 hoặc giải pháp Streamlit hỗ trợ cho phần tương tác cần tùy biến. Tránh phụ thuộc vào cấu trúc DOM nội bộ không ổn định.
3. **Giao diện web mới tách riêng:** kiểm soát hình thức cao nhưng phải thay lớn lớp giao diện và làm lại việc kết nối; chưa được chọn.

## Phạm vi và cấu trúc

Áp dụng thiết kế lên toàn bộ giao diện Streamlit của MVP, không chỉ một trang demo. Giữ nguyên các mục hiện có: Tổng quan, Protocol, Tìm và nhập bài, Sàng lọc V1, Toàn văn V2, Snowballing, Bằng chứng, Kiểm chéo, Đóng góp nhóm, Tổng hợp, Kiểm định, Tác vụ và Xuất hồ sơ. Các mục này tổ chức tám nhóm nghiệp vụ của MVP; không loại bỏ các mục bổ trợ vì có một người vận hành.

Màn hình làm việc có thanh tiêu đề, vùng điều hướng cố định và vùng nội dung chính trong khung cửa sổ. Nội dung dài được cuộn trong vùng làm việc; khung là bố cục cố định, không phải mô phỏng hệ điều hành với nhiều cửa sổ di chuyển. Danh sách giai đoạn phải chỉ ra mục hiện tại và thông tin chờ xử lý; các bước kiểm định có thể xem, lưu và mở lại.

```text
┌─ SLR Engine ───────────────────────────────────────────────┐
│ Dự án đang chọn                         Trạng thái tác vụ │
├──────────────────┬─────────────────────────────────────────┤
│ CÁC GIAI ĐOẠN    │ ┌─ Sàng lọc V1 ─────────────────────┐ │
│  Tổng quan       │ │ Tên paper và abstract              │ │
│  Protocol        │ │ Đề xuất AI · Lý do · Đoạn dẫn      │ │
│ ▸Sàng lọc V1     │ │ [Giữ]  [Loại]  [Chưa chắc]        │ │
│  Toàn văn V2     │ └────────────────────────────────────┘ │
│  Kiểm định       │ Trạng thái kiểm định / việc cần làm   │
└──────────────────┴─────────────────────────────────────────┘
```

Sơ đồ minh họa cấu trúc, không phải bản vẽ pixel hoặc cam kết nút hiện có sẽ được thay bằng ba nút nếu điều đó làm thay đổi luồng duyệt. Tên, trường nhập, điều kiện khóa và hành vi thật đối chiếu với giao diện hiện có cùng đặc tả MVP.

## Hình thức

- Dùng bộ UI kit làm nguồn tham chiếu chính cho hình dạng cửa sổ, viền, menu, nút, icon, các mẫu nền và cách sắp xếp. Ưu tiên độ giống thiết kế cổ điển người dùng chọn, không tự thay thành phong cách hiện đại tối giản.
- Quan sát ảnh người dùng cung cấp cho thấy các nhóm Fonts, Menus, Windows, Controls, Icons & symbols và Patterns, cùng ví dụ màn hình. Ảnh chỉ đủ làm định hướng: chưa xác minh được chi tiết node, font, màu, asset hoặc quyền sử dụng trong file.
- Trước khi lập trình, phải đọc đúng các node và ảnh render chất lượng cao của bộ kit; xác định license và font/asset có quyền sử dụng. Nếu công cụ Figma không khả dụng, ghi là chặn xác minh độ trung thực và tìm cách truy cập hợp lệ; không nhận ảnh tổng quan là bản thông số đầy đủ.
- Kiểu chữ pixel được ưu tiên khi hiển thị đủ dấu tiếng Việt và đọc được; nếu font của kit thiếu glyph, dùng font thay thế có đủ tiếng Việt cho phần văn bản chịu ảnh hưởng và ghi rõ lựa chọn. Không thay văn bản dài bằng hình ảnh.
- Viền, khung, trạng thái chọn, loading, lỗi và các điều khiển phải nhất quán qua mọi trang. Ký hiệu, nút và nhãn cần cho biết chúng thực hiện hành động gì; tránh mô phỏng các nút trang trí không có chức năng.

## Hành vi và tích hợp

- Giữ nguồn dữ liệu, SQLite, protocol, worker, cổng chất lượng, quyền duyệt, bản xuất, backup/restore và luồng SLR hiện hành. Không làm lại hay đổi ý nghĩa nghiệp vụ chỉ để đạt hiệu ứng thị giác.
- V1 tiếp tục hỗ trợ pilot và duyệt theo lô khi đủ điều kiện; V2 duyệt từng bài với toàn văn; thiếu abstract/PDF hoặc sai nguồn được hiển thị rõ. Quyết định của AI, người dùng và người kiểm chéo tiếp tục tách biệt.
- Giữ trạng thái chờ, lỗi, đang chạy, tạm dừng, cần kiểm định và cần duyệt lại; thao tác phải phản ánh trạng thái thật, không dùng số liệu demo thay dữ liệu thực.
- Tương tác giữa thành phần tùy chỉnh và Python phải dùng API được Streamlit hỗ trợ, xử lý cập nhật/rerun, trạng thái form, lỗi và các lần click lặp; không lưu dữ liệu nghiên cứu chỉ ở browser. Thông tin từ paper, PDF hoặc model là dữ liệu không tin cậy và không được chèn thành HTML/JavaScript thực thi.
- Giữ người dùng có thể dùng bàn phím, nhìn thấy vị trí focus và đọc trạng thái qua chữ ngoài màu sắc. Kiểm tra kích thước cửa sổ laptop và khi thu hẹp; cuộn hợp lý thay vì cắt mất trường nhập hoặc điều khiển.
- Không thêm kéo/thả, mô phỏng desktop nhiều cửa sổ, nhiều người đăng nhập, đồng bộ đám mây, hoặc thay backend.

## Tiêu chí kiểm tra sau triển khai

1. Đối chiếu ảnh chụp ứng dụng với các node Figma liên quan ở kích thước tương đương; xác nhận các thành phần, font và asset dùng đúng nguồn, đồng thời ghi những phần chưa thể sao khớp.
2. Mở được từng mục hiện có. Thử tối thiểu một hành trình qua protocol, nhập bài, V1, V2/PDF, bằng chứng, kiểm định và xuất nháp; đối chiếu dữ liệu được lưu sau refresh/restart.
3. Kiểm thử các trạng thái thiếu dữ liệu, lỗi, đang chạy/tạm dừng, phải kiểm định và phải duyệt lại; các nút khóa đúng theo điều kiện nghiệp vụ.
4. Kiểm tra bàn phím/focus, tiếng Việt có dấu và dữ liệu dài trên màn hình laptop; kiểm dữ liệu thật và file nhạy cảm không được gửi ra ngoài do thành phần giao diện.
5. Chạy lại bộ test liên quan và nghiệm thu bằng dữ liệu tổng hợp; các giới hạn đã ghi trong báo cáo nghiệm thu trước, bao gồm đường dẫn Windows dài và dữ liệu thật chưa có, chỉ được đóng khi có bằng chứng mới.

## Các quyết định khi lập kế hoạch

- Người triển khai chọn cách chia component, token và thứ tự chuyển đổi dựa trên node Figma thực tế; ưu tiên một lớp khung/tokens tái sử dụng rồi áp dụng lần lượt cho các màn hình.
- Worktree thử nghiệm hiện tại là `.venv/worktrees/slr-test-tooling`; có các thay đổi MVP chưa commit và các sửa lỗi nghiệm thu chưa gộp. Không xóa .venv gốc hoặc ghi đè nhánh chính khi chuẩn bị.
- Không tạo hoặc sửa file Figma của người dùng, không deploy hay phát hành trong bước thiết kế. Đặc tả này chưa phải phê duyệt triển khai.
