# Tích hợp prototype chính thức vào SLR Engine

Ngày: 05/12/2026 (Asia/Saigon). Trạng thái: người dùng đã duyệt; triển khai và nghiệm thu trên nhánh `feat/official-prototype` đã hoàn tất. Chưa merge main.

Đã qua một lượt rà soát độc lập theo vai trò người lập kế hoạch triển khai; không còn câu hỏi quan trọng cần bổ sung trước khi người dùng duyệt.

## Mục đích và cơ sở

Người dùng yêu cầu triển khai prototype vào project và gọi skill brainstorming. Mục tiêu đề xuất là đưa giao diện 14 màn chính thức vừa hoàn thiện vào ứng dụng nghiên cứu đang hoạt động, với thao tác và dữ liệu thật. Prototype là chuẩn hình thức và bố cục; mã nghiệp vụ hiện hành quyết định điều kiện xử lý và kết quả.

- Bản nguồn: `artifacts/prototypes/slr-engine-official-2026-12-05/manifest.json`, SCR-00 đến SCR-13. Manifest lưu ID màn và tài nguyên Stitch đã tải, đối chiếu với bản chính thức.
- Prototype offline: `artifacts/prototypes/slr-engine-official-2026-12-05/index.html`; ảnh trong `previews/`.
- Thiết kế nền đã được duyệt: `2026-12-04-classic-mac-slr-interface-design.md`, chọn Streamlit cùng component tùy chỉnh, cửa sổ cố định.
- Mã hiện tại: `src/slr_engine/ui/app.py`, `panels.py`, `protocol_inputs.py`, `mac/`; xử lý ở `core/`, `workflows/`, `ai/`.

## Các cách tiếp cận

| Cách | Đánh đổi và quyết định |
| --- | --- |
| Port giao diện vào Streamlit và component được hỗ trợ | Kế thừa kiến trúc đã chọn; dùng được nghiệp vụ hiện hành. Cần điều chỉnh widget và bố cục để bám mẫu. Đây là hướng đề xuất của người thực hiện. |
| Nhúng toàn bộ HTML prototype | Nhanh cho trình diễn, nhưng form và bảng vẫn là dữ liệu giả, không hoàn thành việc tích hợp. Không chọn. |
| Tách frontend web mới và API | Kiểm soát hình thức rộng hơn nhưng phải bổ sung tầng API, trạng thái và vận hành. Không thuộc kiến trúc đã chọn. |

Không xin chọn lại stack đã được quyết định. Người dùng duyệt tài liệu này để xác nhận phạm vi tích hợp hiện tại; các quyết định kỹ thuật dưới đây là đề xuất của người thực hiện.

## Phạm vi và tiêu chí thành công

Toàn bộ 14 màn được áp dụng cùng khung giao diện, font tiếng Việt, menu header quản lý dự án/protocol, sidebar các giai đoạn, thanh cuộn Macintosh, pattern và ghi chú/trợ giúp theo prototype. Giao diện mặc định khi chạy `scripts/start.ps1` là giao diện tích hợp, không phải một trang demo riêng.

Màn hình phản ánh dữ liệu thật của dự án và protocol đang chọn. Không đưa tên Nguyễn An, số lượng paper, ID hoặc trạng thái minh họa từ HTML vào dữ liệu sản phẩm. Không thêm bảng nghiên cứu hay tính năng mới chỉ vì prototype có phần trình bày.

Các form, nút, bảng, file upload/download và quy tắc khóa giữ đủ khả năng của ứng dụng hiện hành, kể cả chức năng AI đã bổ sung sau bản screen spec. Khi bố cục mẫu thiếu một khả năng thật, đặt nó vào nhóm nghiệp vụ tương ứng theo cùng phong cách thay vì bỏ đi. Khi chưa có backend cho một điều khiển minh họa, không đưa điều khiển đó thành nút hoạt động giả.

## Khung giao diện và trạng thái

```text
SLR Engine | Dự án ▼ | Protocol: phiên bản / trạng thái ▼ | Tên dự án
─────────────────────────────────────────────────────────────────────
Giai đoạn nghiên cứu  │ Pattern · Tên màn · Trợ giúp      │ ↑
  Tổng quan           │ Nội dung và dữ liệu thật          │ tay kéo
  Protocol            │ Form / bảng / thông báo           │ rãnh chấm
  …                   │                                   │ ↓
                      │ ← thanh cuộn ngang khi cần →       │ góc
```

- Header chứa tạo/chọn dự án và chọn protocol đã duyệt; chỉnh/sửa protocol đưa tới màn Protocol. Tạo dự án là dialog có kiểm tra tên và lỗi thật từ `create_project`.
- Khi chưa có dự án, hiển thị SCR-00 và tạo dự án qua header. Khi đã có dự án, có thể chọn dự án và mở Tổng quan; không yêu cầu tạo lại dữ liệu cũ.
- Sidebar chứa đúng 13 giai đoạn. Điều hướng dùng trạng thái Streamlit/Python; HTML `SCR-xx.html` chỉ là tham chiếu, không phải URL sản phẩm.
- Chọn dự án khác phải cập nhật danh sách protocol và vô hiệu hóa lựa chọn cũ không còn hợp lệ. Các dữ liệu, key widget và tác vụ phải thuộc đúng dự án/protocol, tránh lẫn form giữa hai dự án. Không tự lưu form đang sửa khi chuyển ngữ cảnh; báo rõ việc cần lưu nếu có thể mất thay đổi.
- Giữ hành vi hiện tại: chưa có protocol được duyệt thì vẫn truy cập Tổng quan và Protocol; các giai đoạn cần protocol hiển thị hướng dẫn và khóa thao tác phụ thuộc.
- Header và vùng điều hướng ổn định; nội dung dài cuộn trong vùng làm việc. Tránh cắt form ở laptop và khi thu hẹp; có thể cuộn ngang vùng bảng khi cần, không ép toàn trang tràn chiều ngang.
- Thanh cuộn, nút mũi tên và tay kéo phải điều khiển được vùng nội dung mà chúng đại diện. Không dựng thanh cuộn trang trí. Ưu tiên CSS/native scrolling; chỉ dùng custom control nếu kết nối được bằng API được hỗ trợ, không xuyên iframe/shadow root hay chọc DOM nội bộ.

## Ánh xạ màn hình

| Màn | Vùng chức năng thật |
| --- | --- |
| SCR-00 | Không có dự án, tạo/chọn dự án |
| SCR-01 | Tổng quan theo protocol, số liệu và trạng thái kiểm định |
| SCR-02 | Tạo/nhập/xuất/gợi ý/sửa/duyệt protocol và cấu hình AI hiện có |
| SCR-03 | Tìm/nhập bài, nguồn thăm dò/chính thức, provenance và trùng lặp |
| SCR-04 | Pilot, nhãn tham chiếu, chạy AI và quyết định sàng lọc V1 |
| SCR-05 | PDF/toàn văn, quyết định V2 và đầu vào thay đổi |
| SCR-06 | Snowballing và đưa bài tìm được qua quy trình V1/V2 |
| SCR-07 | Trích xuất, ô bằng chứng, đối chiếu và duyệt |
| SCR-08 | Kiểm chéo, critic và phân xử |
| SCR-09 | Nhập/xuất gói đóng góp và giải quyết xung đột |
| SCR-10 | Tổng hợp, phản chứng, gap và công cụ AI hiện có |
| SCR-11 | Kiểm định giai đoạn, lịch sử và freshness |
| SCR-12 | Hàng đợi, lỗi, tạm dừng/tiếp tục/chạy lại theo điều kiện thật |
| SCR-13 | Snapshot, readiness, JSON/PRISMA và xuất ZIP |

## Thành phần, tài nguyên và an toàn dữ liệu

- Tiếp tục dùng `mac/` cho tokens/CSS, shell, menu/navigation và thành phần tái sử dụng. Có thể tách các renderer theo màn để giảm `app.py`, chỉ trong phạm vi phục vụ tích hợp; không refactor nghiệp vụ rộng.
- Native Streamlit widget giữ vai trò nhập liệu và gửi lệnh khi đáp ứng được giao diện; component v2 dùng cho menu/điều hướng hoặc điều khiển cần tùy biến, nhận dữ liệu có cấu trúc và trả sự kiện cho Python.
- Nguồn trạng thái có thẩm quyền vẫn là Python session và SQLite. Kiểm tra lại ID dự án/protocol và điều kiện nghiệp vụ khi nhận sự kiện; không tin ID hoặc trạng thái được gửi từ trình duyệt. Không lưu dữ liệu nghiên cứu chỉ trong localStorage.
- Đóng gói font ChiKareGo2 SLR/FindersKeepers SLR có dấu tiếng Việt và thông báo tác giả/giấy phép từ prototype. Asset dùng offline, không phụ thuộc CDN Tailwind/Google Fonts. Font/icon dùng thêm phải có quyền phân phối và ghi nguồn.
- Màu/pattern dùng có tiết chế: tiêu đề, dấu nhận diện, ghi chú, cảnh báo và trạng thái; giữ tương phản, không chỉ dùng màu để truyền đạt. Nội dung trợ giúp phải đúng khả năng thật.
- Paper, PDF, tên dự án, phản hồi model và thông báo lỗi được xử lý như dữ liệu không tin cậy; escape văn bản, không nội suy thành JS/HTML thực thi. Không gửi dữ liệu nghiên cứu sang Stitch/Figma để chạy ứng dụng.
- Tài nguyên phải được khai báo package data và có trong bản cài ZIP; không phụ thuộc thư mục `tmp/` hoặc prototype export lúc chạy.

## Ràng buộc và ngoài phạm vi

Giữ kho dữ liệu, schema, API nghiệp vụ, worker, lease model, chất lượng, quyết định con người, backup và khả năng mở lại dự án hiện có. Không di chuyển/xóa dữ liệu người dùng, không reset DB để phù hợp demo. Không thêm tài khoản, đồng bộ cloud, kéo/chồng cửa sổ, nguồn tìm mới hay deploy trong đợt này.

Không hứa thay thế toàn bộ native widget bằng HTML giống từng pixel. Chuẩn nghiệm thu là bám hình thức, bố cục và các chi tiết đã chọn; mọi sai khác đáng kể do Streamlit phải ghi trong báo cáo kèm ảnh, không âm thầm bỏ header, đổi font, bỏ thanh cuộn hay giữ placeholder.

## Kiểm chứng và bàn giao

1. Lập bảng đối chiếu renderer với đủ 14 màn; xác minh không mất chức năng hiện có ở `app.py`/`panels.py`.
2. Chạy unit/integration và E2E liên quan. Dùng kho dữ liệu tổng hợp tách biệt, không chạy thao tác nghiệm thu vào dữ liệu nghiên cứu của người dùng.
3. Kiểm tra tạo/chọn hai dự án, chuyển protocol, đổi giai đoạn, rerun, kiểm tra trạng thái form và lưu/mở lại; không lẫn dữ liệu hay gửi lệnh lặp khi component rerun.
4. Kiểm tra hành trình protocol → nhập bài → V1 → V2/PDF → bằng chứng → kiểm định → snapshot/xuất nháp, dùng fixtures cho AI/API khi cần; không kết luận chất lượng AI thật từ mock.
5. Kiểm tra trạng thái trống, lỗi, đang chạy/tạm dừng, nút khóa, stale và thiếu readiness; bàn phím/focus, tooltip và thanh cuộn, tiếng Việt dài; chụp đủ 14 màn so prototype ở 1440×1000 và kiểm tra laptop 1280×800, cửa sổ hẹp 1024×768.
6. Xác minh font/asset tải offline và có trong bản đóng gói. Cập nhật hướng dẫn chạy, báo cáo ảnh đối chiếu và các sai khác còn lại; không ghi mọi màn đã đạt nếu mới kiểm tra shell.

## Giao cho bước lập kế hoạch

Sau khi người dùng duyệt, dùng skill `superpowers:writing-plans`. Người lập kế hoạch chọn thứ tự chi tiết, chia module và trường hợp kiểm thử; ưu tiên shell và trạng thái menu, kiểm chứng một màn đầu-cuối, rồi chuyển đủ 14 màn và kiểm tra đóng gói. Nếu thử nghiệm cho thấy một chi tiết bắt buộc không thể thực hiện trong kiến trúc hiện tại, ghi bằng chứng và trình phương án điều chỉnh trước khi đổi kiến trúc.
