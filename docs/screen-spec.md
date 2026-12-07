# SLR Engine — Screen Specification

Ngày lập: 2026-12-04. Phiên bản tài liệu: 1.0. Ngôn ngữ: Tiếng Việt.

## 1. Phạm vi và cơ sở đặc tả

Tài liệu đặc tả giao diện **SLR Engine chạy cục bộ bằng Streamlit**: tạo dự án, lập protocol, tìm tài liệu, sàng lọc, thu thập bằng chứng, kiểm chéo, tổng hợp và xuất hồ sơ. Không bao gồm ứng dụng LitLens trong thư mục `LitLens/`.

Cơ sở đối chiếu:

- [Giao diện và điều hướng](../src/slr_engine/ui/app.py).
- [Các panel nghiệp vụ](../src/slr_engine/ui/panels.py).
- [Các quy tắc xử lý nghiệp vụ](../src/slr_engine/workflow/).
- [Đặc tả MVP](superpowers/specs/2026-12-04-slr-engine-mvp-design.md).
- [Nhật ký triển khai và giới hạn](superpowers/plans/2026-12-04-slr-engine-progress.md).
- [Hướng dẫn sử dụng và vận hành](windows-install.md).

Áp dụng phần Screen Flow, Screen Details và mô tả trường/validation của [skill srs-document](../skills/srs-document/SKILL.md), điều chỉnh theo yêu cầu đầu ra Markdown độc lập. Đây không phải tài liệu SRS đầy đủ theo mẫu FA25.

**Quy ước bằng chứng:** “Hiện tại” là hành vi đọc được từ mã nguồn, chưa đồng nghĩa đã chạy thành công hoặc được nghiệm thu. Các tiêu chí kiểm tra trong tài liệu là kịch bản cần xác minh, không phải kết quả test. Mọi yêu cầu bổ sung chưa có trong mã được ghi rõ ở mục 7.

## 2. Người dùng, khung giao diện và quy tắc chung

### 2.1. Tác nhân

| Tác nhân | Cách tham gia | Quyền thao tác |
|---|---|---|
| Người vận hành/nghiên cứu | Sử dụng ứng dụng trên máy cá nhân | Tạo/chọn dự án; nhập dữ liệu; chạy AI; duyệt; phân xử; xuất hồ sơ |
| Người kiểm chéo độc lập | Nhận và trả phiếu CSV ngoài ứng dụng | Gán nhãn/kiểm bằng chứng qua file; không có màn hình đăng nhập riêng |
| Thành viên đóng góp | Trao đổi gói JSON | Nộp dữ liệu để người vận hành xem và nhận hoặc phân xử |
| Worker | Tiến trình chạy nền | Xử lý hàng đợi; không có quyền duyệt thay người dùng |

Tên người duyệt là dữ liệu khai báo phục vụ truy vết, không phải danh tính đã xác thực. Hiện tại không có hệ thống tài khoản hoặc phân quyền RBAC.

### 2.2. Khung màn hình

```text
┌ Sidebar ─────────────────┬ Nội dung chính ──────────────────────────────┐
│ SLR Engine               │ Tên dự án                                   │
│ Không gian nghiên cứu... │ Tiêu đề/nhóm chức năng của giai đoạn         │
│ [Tạo dự án: mở/thu gọn]   │ Thông báo điều kiện đầu vào                  │
│ [Dự án ▼]                │ KPI / bảng dữ liệu / lịch sử / kết quả AI    │
│ Giai đoạn: 13 lựa chọn   │ Form nhập liệu và hành động                  │
│ [Protocol đã duyệt ▼]     │ Thông báo lỗi, thành công hoặc tải file      │
└──────────────────────────┴─────────────────────────────────────────────┘
```

Giao diện dùng chế độ `wide`, vùng nội dung tối đa 1240 px. Sidebar chứa bộ chọn dự án, radio giai đoạn và bộ chọn protocol đã duyệt. Các mục là trạng thái điều hướng trong cùng ứng dụng, không phải các URL route riêng. Các expander và form được đặc tả như vùng con, không tính thành màn hình độc lập.

### 2.3. Quy tắc áp dụng xuyên màn hình

| ID | Quy tắc |
|---|---|
| BR-01 | Chưa có dự án: chỉ hiển thị trạng thái bắt đầu và chức năng tạo dự án. |
| BR-02 | Chưa chọn được protocol đã duyệt: Tổng quan và Protocol vẫn truy cập được; các mục còn lại hiển thị “Hãy duyệt protocol trước khi tiếp tục.” và không dựng nội dung nghiệp vụ. |
| BR-03 | Phần lớn dữ liệu nghiệp vụ gắn với dự án và protocol đang chọn. Riêng danh sách Tác vụ và ứng viên khử trùng được truy vấn theo dự án. |
| BR-04 | Nguồn thăm dò có thể dùng cho pilot; không tự đi vào tập chính thức, quyết định sàng lọc chính thức hoặc hồ sơ xuất. |
| BR-05 | Đề xuất AI và quyết định đã được con người duyệt là hai lớp dữ liệu riêng. Chạy xong AI không đồng nghĩa đã nhận hoặc loại paper. |
| BR-06 | V1 giữ `INCLUDE` và `Unsure` sang V2. Nhận/loại ở V2 cần PDF đọc được và dẫn chứng toàn văn đúng trang. |
| BR-07 | Thay đổi V1, PDF hoặc bằng chứng có thể làm dữ liệu phụ thuộc cần duyệt lại. Hiển thị cảnh báo tại nơi mã đã hỗ trợ và kiểm lại trước khi lưu/xuất. |
| BR-08 | Tác vụ dài được đưa vào hàng đợi riêng. Nút tạm dừng/tiếp tục ở từng panel; màn hình Tác vụ phục vụ theo dõi và chạy lại job lỗi hoặc tạm dừng. |
| BR-09 | Hồ sơ xuất dựa trên snapshot. Chỉ cho tạo gói chính thức khi kiểm tra readiness không còn vấn đề; gói nháp giữ danh sách vấn đề chưa xử lý. |
| BR-10 | Mẫu SWT302 W7 giữ yêu cầu môn học. Mẫu Tùy chỉnh cho phép khai báo phương pháp và ngưỡng phù hợp; không tự coi nghiên cứu một người là đáp ứng yêu cầu nhóm. |

Các form thông thường lưu bằng nút submit; thay đổi giá trị widget không tự tạo quyết định đã duyệt. Nhiều hành động thành công gọi `st.rerun()` để dựng lại giao diện. Tiến độ không được mô tả là tự cập nhật liên tục: hiện có các nút làm mới thủ công. Nội dung chưa submit và file tải xuống chuẩn bị trong session không được bảo đảm còn nguyên sau khi đóng trình duyệt.

## 3. Danh mục và luồng màn hình

| ID | Tên màn hình | Chức năng chính | Điều kiện đầu vào |
|---|---|---|---|
| SCR-00 | Dự án nghiên cứu / Tạo và chọn dự án | Khởi tạo ngữ cảnh làm việc | Không yêu cầu protocol |
| SCR-01 | Tổng quan | Theo dõi số liệu và kiểm định | Dự án; cần protocol để xem số liệu |
| SCR-02 | Protocol | Tạo, duyệt, sửa phiên bản, nhập/xuất protocol | Dự án |
| SCR-03 | Tìm và nhập bài | OpenAlex, nhập file, kiểm nguồn và khử trùng | Protocol đã duyệt |
| SCR-04 | Sàng lọc V1 | Chốt đầu vào, pilot, AI và duyệt nhãn V1 | Protocol; nguồn chính thức hoặc thăm dò cho pilot |
| SCR-05 | Toàn văn V2 | PDF, AI đọc toàn văn và quyết định từng bài | Protocol; paper chính thức |
| SCR-06 | Snowballing | Duyệt seed, tìm/nhập trích dẫn hai hướng | Protocol; seed V2 hợp lệ để chạy |
| SCR-07 | Bằng chứng | Trích xuất và duyệt ô bằng chứng | Protocol; V2 INCLUDE hiện hành để lưu |
| SCR-08 | Kiểm chéo | Phiếu V1/bằng chứng, critic, phân xử | Protocol; dữ liệu tương ứng để tạo mẫu |
| SCR-09 | Đóng góp nhóm | Trao đổi và phân xử gói thành viên | Protocol |
| SCR-10 | Tổng hợp | Nhận định, hạn chế, gap và phản chứng | Protocol; bằng chứng hợp lệ để duyệt nhận định |
| SCR-11 | Kiểm định | Ghi kết quả kiểm tra từng giai đoạn | Protocol |
| SCR-12 | Tác vụ | Xem hàng đợi, lỗi, chạy lại | Protocol theo chặn điều hướng hiện tại |
| SCR-13 | Xuất hồ sơ | Snapshot, readiness, PRISMA, ZIP | Protocol |

```mermaid
flowchart TD
    P[SCR-00 Dự án] --> O[SCR-01 Tổng quan]
    O --> R[SCR-02 Protocol]
    R --> D[SCR-03 Tìm và nhập bài]
    D --> V1[SCR-04 Sàng lọc V1]
    V1 --> V2[SCR-05 Toàn văn V2]
    V2 --> S[SCR-06 Snowballing]
    S -->|Paper mới| V1
    V2 --> E[SCR-07 Bằng chứng]
    V1 --> C[SCR-08 Kiểm chéo]
    E --> C
    T[SCR-09 Đóng góp nhóm] --> D
    T --> E
    E --> Y[SCR-10 Tổng hợp]
    Y -->|Tìm phản chứng| D
    E --> X[SCR-13 Xuất hồ sơ]
    X -->|Snapshot cho AI| Y
    Y -->|Tạo snapshot cập nhật| X
    K[SCR-11 Kiểm định] -. Xác nhận các giai đoạn .-> X
    J[SCR-12 Tác vụ] -. Theo dõi xử lý nền .-> V1
    J -. Theo dõi xử lý nền .-> V2
    J -. Theo dõi xử lý nền .-> E
    J -. Theo dõi xử lý nền .-> Y
```

Mũi tên thể hiện trình tự nghiệp vụ và quan hệ dữ liệu, không hàm ý có nút chuyển bước trực tiếp. Người dùng đổi màn hình qua sidebar và có thể quay lại các mục bất kỳ; thao tác nghiệp vụ vẫn phải qua validation.

## 4. Đặc tả từng màn hình

### SCR-00 — Dự án nghiên cứu / Tạo và chọn dự án

**Kích hoạt:** Mở ứng dụng hoặc mở expander “Tạo dự án” trên sidebar.

**Mục đích và bố cục:** Người vận hành tạo vùng dữ liệu nghiên cứu. Khi chưa có dự án, nội dung chính gồm tiêu đề “Dự án nghiên cứu” và lời nhắc “Tạo dự án để bắt đầu chuẩn bị protocol.” Expander tạo dự án mặc định mở khi danh sách rỗng; khi đã có dữ liệu thì dùng bộ chọn “Dự án”.

| Trường/hành động | Kiểu và mặc định | Quy tắc/kết quả |
|---|---|---|
| Tên dự án | Text; rỗng | Không được rỗng sau khi bỏ khoảng trắng |
| Tạo dự án | Nút primary | Tạo project, tải lại danh sách; không có cam kết tự chọn project vừa tạo |
| Dự án | Selectbox; danh sách project hiện có | Hiển thị title; ID là định danh lựa chọn |

**Luồng chính:** Nhập tên → Tạo dự án → danh sách được dựng lại → chọn dự án → vào Tổng quan hoặc Protocol.

**Lỗi/trạng thái:** Tên rỗng hiển thị “Tên dự án không được để trống”. Hiện chưa có giao diện đổi tên, nhân bản hoặc xóa dự án trong SLR Engine.

**Tiêu chí kiểm tra AC-00:** Tạo tên hợp lệ sinh một project có thể chọn lại; tên chỉ có khoảng trắng bị từ chối; trạng thái chưa có project không hiển thị form sàng lọc.

### SCR-01 — Tổng quan

**Kích hoạt:** Sidebar → Tổng quan.

**Mục đích và bố cục:** Trình bày chuỗi nghiên cứu, bốn KPI nằm cùng hàng, các số đếm chi tiết và bảng kiểm định giai đoạn.

| Vùng hiển thị | Nội dung |
|---|---|
| Chuỗi quy trình | Protocol → Tìm kiếm → V1 → V2 → Trích dẫn → Bằng chứng → Kiểm chéo → Tổng hợp |
| KPI | Paper chính thức; Chờ quyết định V1; Chờ quyết định V2; Đã nhận V2 |
| Tiến độ nguồn | Lượt nhập/trang nguồn, nguồn chưa hoàn tất, lượt tìm chưa hoàn tất |
| Tiến độ quyết định | V1 đã duyệt, giữ sang V2, không lấy được toàn văn |
| Tiến độ bằng chứng | Số paper có ô bằng chứng đã lưu |
| Bảng kiểm định | Giai đoạn, Kiểm định, Ghi chú; trạng thái “Chưa ghi nhận”, “Đang kiểm tra”, “Đã xác nhận”, “Cần điều chỉnh”, hoặc “Cần xem lại” |

**Luồng chính:** Chọn protocol đã duyệt → đọc số liệu → chuyển tới giai đoạn cần xử lý qua sidebar. Sửa xác nhận tại SCR-11.

**Trạng thái:** Chưa có protocol hiển thị “Duyệt protocol để xem tiến độ các bước của nghiên cứu.” Số liệu theo protocol đang chọn; tình trạng PDF được kiểm lại khi tạo snapshot. Số paper có bằng chứng không chứng minh đã đủ tất cả trường.

**Tiêu chí kiểm tra AC-01:** Đổi protocol thay đổi bộ số liệu tương ứng; kiểm định có đầu vào mới hiển thị “Cần xem lại” theo `review_freshness`.

### SCR-02 — Protocol

**Kích hoạt:** Sidebar → Protocol.

**Mục đích và bố cục:** Các expander gợi ý từ đề tài và nạp bản đã duyệt; bộ chọn mẫu; form protocol; bảng lịch sử; expander trao đổi JSON.

| Nhóm trường | Kiểu/mặc định | Bắt buộc và validation |
|---|---|---|
| Đề tài; Model gợi ý | Textarea; text `qwen3.5:4b` | Cả hai cần có khi yêu cầu AI gợi ý |
| Mẫu | Select: `Tùy chỉnh`, `SWT302 W7`; mặc định Tùy chỉnh | Chọn một mẫu |
| Câu hỏi nghiên cứu | Textarea | Bắt buộc |
| Khoảng trống dự kiến ban đầu | Textarea | Tùy chọn |
| P, I, C, O | Bốn text input | Giá trị văn bản; không có validation buộc điền cả bốn |
| Nguồn tìm kiếm | Textarea; `OpenAlex` | Ít nhất một nguồn; mỗi dòng một nguồn |
| Chuỗi tìm kiếm | Textarea | Bắt buộc |
| Truy vấn riêng theo nguồn | Textarea | Tùy chọn; mỗi dòng `Nguồn \| Truy vấn`, không lặp tên nguồn |
| Năm xuất bản bắt đầu | Text | Tùy chọn; bốn chữ số ASCII, từ 1000; không sau năm của ngày dừng |
| Ngày dừng tìm kiếm | Date input | Lưu dạng ISO; widget khởi tạo theo ngày hiện tại của môi trường chạy |
| Tiêu chí chọn; Tiêu chí loại | Hai textarea | Mỗi nhóm ít nhất một dòng không rỗng |
| Nhánh đủ điều kiện | Textarea | Ít nhất một dòng; ứng dụng sinh mã B1, B2… |
| Ngưỡng pilot | Number inputs | Số tham chiếu ≥1, mặc định 24; recall/precision trong [0,1], mặc định 1/0; loại nhầm và đầu ra lỗi ≥0, mặc định 0 |
| Tỷ lệ kiểm chéo | Number inputs | V1 và bằng chứng trong [0,1], mặc định 0,20; ngưỡng bất đồng ô mặc định 0,10 |
| Cổng chất lượng | Số lượng, tỷ lệ và checkbox | P1 ≥0, mặc định 12; P2/P3/P4 mặc định 0,90/0,50/0,50; P5 mặc định bật |
| Trường bằng chứng tùy chỉnh | Textarea | Mỗi dòng `Tên:text`, `Tên:number` hoặc `Tên:url`; tên không trùng, không rỗng |
| Ánh xạ cổng chất lượng | Text | Mặc định Tool/LLM, Kết quả, Hạn chế, Metric; khi cổng tương ứng bật phải trỏ tới trường của schema tùy chỉnh |
| Snowballing; yêu cầu phản chứng | Checkbox; bật | Một số cấu hình bị khóa ở SWT302 W7 |
| Phiên bản gốc; lý do sửa | Selectbox; text | Khi sửa, bản gốc phải đã duyệt và thuộc dự án; bắt buộc lý do |
| Người duyệt | Text | Bắt buộc khi duyệt |

**Hành động:**

- “Tạo gợi ý protocol” gọi model và hiển thị JSON; “Đưa gợi ý vào biểu mẫu” nạp các trường được hỗ trợ. Người dùng kiểm lại trước khi duyệt.
- “Nạp nội dung để sửa” đưa cấu hình từ protocol gốc vào form và chọn bản gốc cho lần sửa.
- “Lưu và duyệt protocol” tạo bản nháp hoặc bản sửa rồi gọi duyệt. Hiện không có nút lưu nháp riêng. Nếu bước duyệt lỗi sau khi lưu draft, draft có thể xuất hiện trong lịch sử.
- “Tải protocol” xuất `slr-protocol.json` của bản đã duyệt.
- Nhập JSON → xem trước content → khai báo người duyệt → “Duyệt và nhập protocol”; kiểm cấu trúc, nội dung và hash.

**Luồng chính:** Chọn mẫu → nhập RQ, tiêu chí, nguồn và cấu hình → Lưu và duyệt → chọn bản đã duyệt ở sidebar → SCR-03.

**Lỗi/trạng thái:** Thiếu RQ, nguồn, query, tiêu chí hoặc nhánh bị từ chối; cấu hình tỷ lệ sai, ánh xạ sai, JSON không hợp lệ hoặc hash không khớp hiển thị lỗi. Lỗi kết nối/model gợi ý không thay thế việc duyệt thủ công.

**Tiêu chí kiểm tra AC-02:** Protocol hợp lệ xuất hiện trong bộ chọn bản đã duyệt; bản sửa giữ quan hệ bản gốc và lý do; JSON bị đổi nội dung nhưng giữ hash cũ không nhập được.

### SCR-03 — Tìm và nhập bài

**Kích hoạt:** Sidebar → Tìm và nhập bài. Áp dụng BR-02, BR-04.

**Bố cục:** Tìm OpenAlex → bảng lượt tìm và nút điều khiển → form nhập file → bảng paper → nguồn/hash → lỗi nguồn → phân xử trùng.

| Trường/hành động | Kiểu/mặc định | Quy tắc/kết quả |
|---|---|---|
| Truy vấn OpenAlex | Text; query riêng OpenAlex hoặc query chung trong protocol | Query ngoài protocol cần thông tin duyệt/lý do theo workflow |
| Lượt tìm thăm dò | Checkbox; tắt | Chọn phạm vi exploratory thay vì official |
| Người duyệt truy vấn bổ sung; Lý do | Text | Dùng để ghi nhận truy vấn bổ sung |
| Bắt đầu tìm kiếm | Nút | Tạo lượt tìm xử lý nền |
| Lượt tìm kiếm | Selectbox và bảng | Chọn lượt để tạm dừng, tiếp tục hoặc cập nhật trạng thái |
| Nguồn dữ liệu; Truy vấn đã sử dụng | Text; nguồn mặc định OpenAlex | Query nhập file không được rỗng |
| Mục đích bản nhập | Select: `main`, `counter` | Tìm kiếm chính hoặc phản chứng |
| Bản nhập thăm dò | Checkbox | Bị vô hiệu hóa khi chọn phản chứng |
| Người duyệt; lý do/ngữ cảnh bản nhập | Text | Cả hai bắt buộc cho bản nhập phản chứng |
| File đầu vào | Upload `.csv`, `.ris`, `.bib` | Chưa có file: vô hiệu hóa “Nhập bản ghi” |
| Nhập bản ghi | Nút | Parse, lưu nguồn gốc, chuẩn hóa, khử trùng; báo số nhận/tạo/gộp |
| Tệp nguồn và hash | Expander + bảng | ID, nguồn, phạm vi, ngày, SHA-256 |
| Xác nhận hash nguồn cũ | Nguồn + SHA-256 + người xác nhận + căn cứ | Chỉ khi có nguồn thiếu hash; cần hash gốc đã đối chiếu độc lập |
| Bản ghi lỗi | Bảng + chọn bản ghi + người phân xử + lý do | “Ghi nhận bản ghi không sử dụng được” lưu kết luận |
| Ứng viên trùng | Bảng + select + người phân xử | `keep_both`, `keep_a`, `keep_b`; lưu quyết định khử trùng |

**Luồng chính:** Tìm trực tiếp hoặc nhập file → theo dõi hoàn tất nguồn → xử lý lỗi/ứng viên trùng → sang SCR-04 chốt tập V1.

**Lỗi/trạng thái:** Thiếu cấu hình OpenAlex API key hiện thông tin cấu hình. File không đọc được, query rỗng, lỗi API hoặc tiếp tục lượt không hợp lệ hiển thị lỗi. Bảng paper tại màn hình này bao gồm cả nguồn thăm dò. Danh sách ứng viên trùng lấy theo project, không được mô tả là đã lọc riêng protocol.

**Tiêu chí kiểm tra AC-03:** Nhập file hợp lệ hiện số đếm và nguồn/hash; file thiếu query bị chặn; nguồn thăm dò không tự vào tập V1 chính thức; quyết định giữ/gộp trùng được lưu.

### SCR-04 — Sàng lọc V1

**Kích hoạt:** Sidebar → Sàng lọc V1.

**Bố cục:** Expander pilot/AI ở trên; bên dưới là bộ chọn paper chính thức, metadata, abstract, quyết định gần nhất, lịch sử và form duyệt tay. Pilot vẫn có thể xuất hiện khi chỉ có paper thăm dò.

| Nhóm | Trường và hành động | Validation/kết quả |
|---|---|---|
| Tập đầu vào | Checkbox thăm dò; “Chốt tập đầu vào V1”; select tập đã chốt | Lưu tập ID cố định; chưa có tập thì yêu cầu chốt trước |
| Tạo lượt | Model `qwen3.5:4b`; loại pilot/full; cỡ mẫu mặc định min(24, số bài); seed 42; bài đối chứng | Cỡ mẫu 1..số bài; số đối chứng không vượt cỡ mẫu; full cần pilot đã duyệt cùng protocol/model/prompt/cấu hình |
| Nhãn tham chiếu | Xuất `pilot-reference.csv`, nhập CSV hoặc chọn bài/gán nhãn/người gán | Chỉ nhập tham chiếu khi `awaiting_reference`; phải đủ nhãn trước “Khóa nhãn và chạy pilot” |
| Theo dõi lượt | Bảng ID, loại, model, trạng thái, ngày, tập đầu vào, pilot đã duyệt | Chọn lượt; tạm dừng/tiếp tục/cập nhật |
| Kết quả AI | Paper, tiêu đề, label, reason, quote, needs_review; chi tiết đánh giá JSON | Không tự thay nhãn người dùng |
| Duyệt theo lô | Multiselect đề xuất rõ + người duyệt → “Xác nhận các bài đã chọn” | Chỉ lượt full và đề xuất không có needs_review; phải chọn bài và nhập người duyệt |
| Duyệt pilot | Báo cáo JSON + người duyệt → “Duyệt pilot” | Phải đạt ngưỡng pilot; không dùng nút duyệt lô của full |
| Duyệt tay | Nhãn `INCLUDE`/`EXCLUDE`/`Unsure`; lý do; đoạn dẫn; người duyệt | Bắt buộc lý do và người duyệt; đoạn dẫn nếu có phải thuộc title hoặc abstract |

**Luồng chính:** Chốt đầu vào → tạo pilot → gán đầy đủ tham chiếu độc lập → khóa và chạy → xem báo cáo → duyệt pilot → tạo full → duyệt đề xuất rõ theo lô; ca cần xem riêng dùng form tay.

**Lỗi/trạng thái:** Không có paper chính thức hiện lời nhắc nguồn chính thức/thăm dò. Thiếu abstract: không được loại nếu thiếu dẫn chứng từ tiêu đề; có thể giữ Unsure. Thiếu nhãn tham chiếu hoặc pilot chưa đạt không được mở bước tương ứng. Thao tác duyệt tay tạo lịch sử quyết định.

**Đầu ra:** Quyết định V1 có reviewer, thời điểm, lý do; INCLUDE/Unsure là đầu vào V2.

**Tiêu chí kiểm tra AC-04:** Khóa pilot thiếu tham chiếu bị chặn; chưa duyệt pilot không tạo full hợp lệ; chạy AI không tự thay V1; EXCLUDE bài thiếu abstract và thiếu dẫn chứng bị từ chối.

### SCR-05 — Toàn văn V2

**Kích hoạt:** Sidebar → Toàn văn V2 → chọn paper chính thức. Bộ chọn hiện tại không lọc sẵn chỉ các bài qua V1; workflow kiểm điều kiện khi thao tác.

**Bố cục:** Metadata/abstract → vùng tài liệu → expander đọc toàn văn bằng Ollama → lịch sử và form quyết định V2.

| Vùng | Trường/hành động | Quy tắc/kết quả |
|---|---|---|
| Lấy PDF | URL open access nếu có; “Tải PDF open access” | Tải từ metadata qua workflow |
| Nhập PDF | Upload `.pdf`; “Lưu PDF” | Chưa có file thì nút bị khóa; tạo phiên bản tài liệu |
| Xem tài liệu | Trạng thái, số trang, “Mở PDF đã lưu”, số trang, văn bản trích xuất chỉ đọc | Chỉ cung cấp PDF tải xuống khi integrity verified; số trang 1..tổng trang đã trích |
| Bản chép tay | Số trang 1..10000, văn bản, người xác nhận, checkbox đối chiếu PDF gốc | Phải tick xác nhận; lưu bản chép và phiên bản tài liệu mới |
| AI đọc V2 | Model `qwen3.5:4b`; tạo lượt; chọn lượt; tạm dừng/tiếp tục/cập nhật; JSON tóm tắt | Đề xuất vẫn cần người dùng duyệt |
| Quyết định | Nhãn `INCLUDE`, `EXCLUDE`, `Unsure`, `UNAVAILABLE`; lý do; quote; trang từ 1; PICO khớp; người duyệt | Người duyệt/lý do bắt buộc; INCLUDE/EXCLUDE cần PDF parsed và quote đúng trang |

**Luồng chính:** Chọn bài V1 đã giữ → tải/nhập PDF → đọc PDF/văn bản hoặc chạy AI → nhập nhãn, lý do, trang và dẫn chứng → Lưu quyết định.

**Trạng thái đặc biệt:** PDF có trang trống báo số trang chưa có văn bản; bản chép tay có cảnh báo và thông tin số trang do người dùng cung cấp nếu parser chưa xác minh được. UNAVAILABLE là kết luận có người duyệt, không tự sinh chỉ vì tải thất bại. V1/PDF thay đổi làm quyết định V2 cũ có thể cần xem lại.

**Lỗi:** “Bài cần được giữ ở V1 trước khi xét V2.”; “Cần PDF đọc được để nhận hoặc loại ở V2.”; “Trích dẫn không tìm thấy trên trang PDF đã chọn.” Hiện không có OCR tự động hoặc trình đọc PDF nhúng riêng.

**Tiêu chí kiểm tra AC-05:** Bài chưa qua V1 không lưu được V2; dẫn chứng sai trang bị chặn; lưu bản chép cần xác nhận; thay PDF/V1 được nhận diện khi kiểm tính hiện hành V2.

### SCR-06 — Snowballing

**Kích hoạt:** Sidebar → Snowballing.

**Bố cục:** Bảng seed gợi ý → form duyệt seed → chọn seed → xác nhận lại seed → tìm/nhập từng hướng → bảng lượt trích dẫn và điều khiển.

| Trường/hành động | Kiểu/mặc định | Quy tắc |
|---|---|---|
| Seed đã nhận V2 | Selectbox | Chỉ liệt kê paper có V2 INCLUDE hiện hành |
| PICO khớp | Multiselect P/I/C/O | Phải khớp V2; SWT302 cần ít nhất ba yếu tố |
| Số trích dẫn; Người chọn seed | Số ≥0; text | Reviewer bắt buộc; các điều kiện seed kiểm ở workflow |
| Duyệt seed | Submit | SWT302 cần DOI, seed từ phễu chính và không lặp seed của reviewer |
| Xác nhận lại seed | Người xác nhận + lý do | Dùng sau thay đổi V2/PICO; seed vẫn phải hợp lệ |
| Hướng | `back`, `fwd` | Hiển thị Backward/Forward |
| Danh sách từ seed | Upload CSV/RIS/BibTeX | Cần file khi “Nhập một lượt” |
| Số bài đã lướt | Số ≥0 | Không nhỏ hơn số bản ghi nhập |
| Bộ lọc P/I | Text | Bắt buộc với seed trên 200 trích dẫn |
| Tìm trích dẫn qua OpenAlex | Nút | Seed cần OpenAlex ID; nếu thiếu thì dùng nhập tay |
| Theo dõi lượt | ID, hướng, trạng thái, cursor, lỗi, đã lướt, đã thêm | Chọn lượt để tạm dừng/tiếp tục/cập nhật |

**Luồng chính:** Duyệt seed → chọn hướng → tìm qua OpenAlex hoặc nhập danh sách → theo dõi → đưa bài mới qua SCR-04 và SCR-05.

**Lỗi/trạng thái:** Không có V2 INCLUDE thì chưa có form duyệt seed. Mỗi hướng có giới hạn một lượt theo workflow hiện tại; chạy lặp bị từ chối. Seed cần xác nhận lại khi V2/PICO thay đổi. Thiếu metadata/truy xuất chưa đủ phải kiểm nguồn hoặc nhập thủ công.

**Tiêu chí kiểm tra AC-06:** Seed sai PICO không duyệt được; số đã lướt nhỏ hơn số nhập bị chặn; bài mới giữ provenance seed/hướng và chưa tự trở thành V2 INCLUDE.

### SCR-07 — Bằng chứng

**Kích hoạt:** Sidebar → Bằng chứng → chọn paper chính thức. Bộ chọn chung chưa lọc V2 INCLUDE; thao tác lưu và trích xuất kiểm ở workflow.

**Bố cục:** Metadata/abstract → expander trích nhiều paper → bảng bằng chứng đã duyệt → expander đề xuất AI → form một ô → rubric SWT302.

| Vùng | Trường/hành động | Quy tắc/kết quả |
|---|---|---|
| Trích xuất nhiều paper | Multiselect các bài V2 INCLUDE; model; đưa vào hàng đợi | Phải chọn ít nhất một; báo số xếp hàng và lỗi riêng từng paper |
| Trích xuất một paper | Model; bắt đầu; chọn lượt; trạng thái; tạm dừng/tiếp tục/cập nhật | Gắn với PDF và quyết định V2 đầu vào |
| Bảng đề xuất | ID, trường, giá trị, trang, đoạn dẫn, trạng thái, chi tiết | Đề xuất `needs_review` có thể chọn để duyệt |
| Duyệt đề xuất | Người duyệt; xác nhận kết quả số; xác nhận metric | Lưu bằng chứng có liên kết đề xuất; các cờ chỉ hợp lệ với trường tương ứng |
| Nhập tay một ô | Trường; giá trị; xác nhận số/metric; trang PDF; quote; người duyệt | Trường, giá trị, reviewer bắt buộc; paper phải V2 INCLUDE hiện hành |
| Kiểu tùy chỉnh | text/number/url từ protocol | number phải là số hữu hạn; URL dùng http/https |
| Dẫn chứng | Trang và quote | Với giá trị có dữ liệu, kiểm PDF hiện tại và đoạn nguyên văn; N/A được workflow xử lý riêng |

Mẫu SWT302 dùng 10 trường: **Paper, Tool/LLM, Dataset, Metric, Đối chứng, Kết quả, Code, Hạn chế, Gần RQ, Tin cậy**. Tùy chỉnh dùng schema đã khai báo; nếu không có schema riêng thì dùng danh sách mặc định. Giá trị Gần RQ phải khớp PICO đã duyệt ở V2.

**Rubric SWT302:** Chỉ hiện với mẫu SWT302 W7. Cần lưu ô Tin cậy trước; chọn ô, trả lời bốn câu YES/NO, chọn các bằng chứng cho từng câu và người duyệt → “Lưu rubric”.

**Luồng chính:** Chọn bài đã nhận → trích thử hoặc nhập tay → đối chiếu PDF → duyệt từng đề xuất/ô → hoàn thiện các trường và rubric nếu cần → SCR-08.

**Lỗi/trạng thái:** Không có bài nhận V2 thì vùng trích nhiều paper hiện lời nhắc. Sai schema, sai kiểu, sai quote, bằng chứng/đề xuất cũ do V2/PDF thay đổi bị từ chối theo workflow. Cờ số hoặc metric là xác nhận của reviewer, không tự suy ra chỉ từ chuỗi giá trị.

**Tiêu chí kiểm tra AC-07:** Bài chưa V2 INCLUDE không lưu được; URL/số sai kiểu bị chặn; quote sai không được nhận; duyệt đề xuất giữ liên kết về proposal; N/A không được xác nhận là kết quả số.

### SCR-08 — Kiểm chéo

**Kích hoạt:** Sidebar → Kiểm chéo.

**Bố cục:** Phiếu kiểm chéo độc lập V1 → kiểm chéo bằng chứng → critic → bảng bất đồng và phân xử.

| Vùng | Đầu vào/hành động | Kết quả/validation |
|---|---|---|
| Lấy mẫu V1 | Seed ≥0 mặc định 42; tỷ lệ 0,01..1 mặc định 0,20; tạo phiếu | Hiện mã phiếu và tải `v1-review.csv`; không lộ nhãn/lý do/đề xuất ban đầu |
| Nhập phiếu V1 | Mã phiếu + CSV hoàn thành | Nút bị khóa nếu thiếu mã/file; báo số quyết định đã nhập |
| Lấy mẫu bằng chứng | Seed 42; tỷ lệ 0,01..1 mặc định 0,20 | Hiện mã và tải `evidence-review.csv` |
| Nhập phiếu bằng chứng | Mã phiếu + CSV | Kiểm dữ liệu liên quan còn hiện hành; báo số ô đã nhập |
| Kiểm một ô | Chọn ô, giá trị người kiểm chéo, người kiểm, ghi chú | “Lưu kiểm chéo bằng chứng” ghi đối chiếu |
| Critic | Chọn ô + model `qwen3.5:4b` | “Đưa ô vào hàng đợi critic” tạo job; không thay quyết định người dùng |
| Xử lý critic | Chọn nhận xét pending, kết luận, lý do, người xử lý | Lưu kết luận critic |
| Bất đồng | Loại, ID kiểm, paper, giá trị ban đầu/kiểm chéo, ghi chú | Chọn bất đồng, nhập kết luận/lý do/người phân xử → lưu |

**Luồng chính:** Tạo mẫu → gửi file ngoài ứng dụng → nhập file đã kiểm → xem bất đồng → lưu phân xử → nếu cần sửa dữ liệu gốc thì quay SCR-04 hoặc SCR-07.

**Quy tắc:** Tỷ lệ mặc định của widget không thay thế yêu cầu của protocol. SWT302 yêu cầu mẫu V1 có cả giữ và loại nếu cả hai tồn tại; mẫu bằng chứng theo yêu cầu tối thiểu của protocol và cổng xuất. Lưu phân xử không tự sửa nhãn hoặc ô gốc. Bảng bất đồng hiện tại được truy vấn từ chênh lệch giá trị, nên không được coi mọi dòng còn hiển thị là chưa phân xử.

**Lỗi/trạng thái:** Thiếu dữ liệu để tạo mẫu, mã phiếu/file sai hoặc dữ liệu nguồn đã thay đổi hiển thị lỗi. Không có ô bằng chứng thì chưa hiển thị form kiểm một ô/đưa ô cho critic.

**Tiêu chí kiểm tra AC-08:** Phiếu V1 giữ tính mù; CSV sai phiếu không nhập được; phân xử giữ lịch sử và không âm thầm ghi đè dữ liệu gốc.

### SCR-09 — Đóng góp nhóm

**Kích hoạt:** Sidebar → Đóng góp nhóm.

**Bố cục:** Tạo/tải gói → nhập JSON → chọn gói đã nhập → bảng quyết định và bằng chứng → expander phân xử.

| Trường/hành động | Quy tắc/kết quả |
|---|---|
| Tên thành viên + tạo gói | Xuất dữ liệu theo project/protocol; tải `slr-contribution.json` sau khi chuẩn bị thành công |
| Nhập gói đóng góp | Chỉ JSON; chưa có file thì “Nhập gói” bị khóa; kiểm hợp đồng dữ liệu qua workflow |
| Chọn gói đã nhập | Hiển thị thành viên; ID dùng để phân biệt gói |
| Bảng quyết định | ID, paper, stage, label, reason, reviewer, status |
| Nhận quyết định | Chọn mục pending → nhận qua workflow; dữ liệu xung đột cần phân xử |
| Bảng bằng chứng | ID, paper, field, value, reviewer, status |
| Nhận bằng chứng | Chọn mục pending → nhận qua workflow |
| Phân xử | Loại decision/evidence; mục pending; `keep_existing`/`use_imported`; reviewer; lý do |

**Luồng chính:** Nhập gói → đọc bảng → nhận các mục hợp lệ → phân xử phần chưa thống nhất → xem lại các giai đoạn liên quan và tạo snapshot cập nhật.

**Lỗi/trạng thái:** Chưa có gói nhập thì dừng sau vùng nhập/xuất. Gói sai hoặc không đáp ứng kiểm tra protocol/provenance bị từ chối theo workflow. Nộp gói không đồng nghĩa mọi dữ liệu được nhận. Không có chức năng gửi file hoặc cộng tác trực tuyến tích hợp.

**Tiêu chí kiểm tra AC-09:** Gói hợp lệ hiển thị thành viên và mục chờ; nhận từng mục thay đổi trạng thái phù hợp; phân xử ghi người/lý do và xử lý theo lựa chọn giữ cũ/dùng nhập.

### SCR-10 — Tổng hợp

**Kích hoạt:** Sidebar → Tổng hợp.

**Bố cục:** Bảng nhận định đã duyệt → expander AI/phản chứng → bảng và form hạn chế review → form nhận định → bảng và form gap.

| Nhóm | Trường/hành động | Validation/kết quả |
|---|---|---|
| AI tổng hợp | Model; snapshot; tạo gợi ý; chọn lượt; tạm dừng/tiếp tục/làm mới | Cần snapshot có bằng chứng; chưa có snapshot thì hướng dẫn tạo tại SCR-13 |
| Duyệt gợi ý | Chọn pending, RQ, người duyệt | Duyệt thành nhận định có liên kết bằng chứng |
| So sánh giữa các lô | Multiselect gợi ý → “Tạo gợi ý tổng hợp giữa các lô” | Workflow yêu cầu lượt cơ sở hoàn tất và chọn 2..50 gợi ý thuộc lượt |
| Phản chứng | RQ, khoảng trống, model → gợi ý query; chọn query, người duyệt và lý do → tìm OpenAlex | Tạo lượt tìm purpose counter; paper mới vẫn qua V1/V2 |
| Hạn chế review | Loại, mô tả, người duyệt | Cả ba bắt buộc; loại: độ phủ, ngôn ngữ, thiên lệch công bố, truy xuất toàn văn, khác |
| Nhận định thủ công | RQ, nội dung, bằng chứng hỗ trợ, bằng chứng trái chiều, người duyệt | RQ/nội dung/reviewer và ít nhất một bằng chứng hỗ trợ bắt buộc |
| Gap | RQ, mô tả, loại GAP-T/M/D/C, bằng chứng hạn chế, trái chiều, giải quyết, tính khả thi/thu hẹp, người duyệt | RQ, mô tả, loại hợp lệ, bằng chứng hỗ trợ, tính khả thi và reviewer bắt buộc |

**Luồng chính:** Duyệt bằng chứng → tạo snapshot ở SCR-13 → trở lại đây để chạy AI hoặc viết nhận định → kiểm nguồn hỗ trợ/trái chiều → duyệt nhận định/gap → ghi hạn chế → tìm phản chứng nếu cần → hoàn tất sàng lọc bổ sung → tạo snapshot mới để xuất.

**Quy tắc:** AI tổng hợp theo lô tối đa tám paper; tổng hợp chung giữa các lô là hành động riêng. Danh sách ứng viên bằng chứng không đảm bảo mọi mục còn hợp lệ: khi lưu nhận định/gap sẽ kiểm V2, PDF và bằng chứng hiện hành. Không diễn giải gap thành khẳng định không có nghiên cứu ở ngoài phạm vi tìm kiếm.

**Lỗi/trạng thái:** Không có snapshot hoặc bằng chứng thì không tạo tổng hợp hợp lệ. Bằng chứng thay đổi, gợi ý không còn pending, model/prompt thay đổi hoặc chọn sai gợi ý bị chặn. Nhận định mới không tự xuất hiện trong snapshot đã tạo trước đó.

**Tiêu chí kiểm tra AC-10:** Nhận định thiếu bằng chứng bị từ chối; bằng chứng stale không lưu được; phản chứng tạo lượt tìm có reviewer/lý do; snapshot mới giữ nhận định đã duyệt.

### SCR-11 — Kiểm định

**Kích hoạt:** Sidebar → Kiểm định.

**Bố cục:** Bảng trạng thái giai đoạn và form ghi kết quả.

| Trường | Kiểu/miền giá trị | Quy tắc |
|---|---|---|
| Giai đoạn | Select: protocol, discovery, v1, v2, snowball, evidence, crosscheck, quality, synthesis | Một trong chín giai đoạn |
| Kết quả kiểm định | reviewing / approved / needs_changes | Hiển thị Đang kiểm tra / Đã xác nhận / Cần điều chỉnh |
| Người kiểm định | Text | Bắt buộc |
| Nhận xét | Textarea | Có thể để trống theo validation hiện tại |
| Lưu kết quả | Submit | Ghi bản kiểm định mới, thời điểm và người thực hiện |

**Luồng chính:** Kiểm dữ liệu tại giai đoạn → chọn kết quả → nhập người kiểm định và nhận xét → lưu → bảng và Tổng quan phản ánh lần ghi mới.

**Trạng thái:** Giai đoạn chưa ghi có “Chưa ghi nhận”. Nếu dữ liệu thay đổi sau xác nhận thì có thể hiện “Cần xem lại” theo hàm freshness. Xác nhận bằng tay không bỏ qua các kiểm tra readiness và chất lượng khi xuất.

**Tiêu chí kiểm tra AC-11:** Không có người kiểm định thì không lưu; xác nhận có thời điểm và lịch sử; đầu vào đổi được phản ánh theo freshness thay vì mặc nhiên giữ hiệu lực.

### SCR-12 — Tác vụ

**Kích hoạt:** Sidebar → Tác vụ. Hiện chịu chặn protocol chung dù dữ liệu job lấy theo project.

**Bố cục:** Tiêu đề “Tiến độ xử lý”, bảng các job, bộ chọn job chạy lại khi có failed/paused, nút làm mới.

| Thành phần | Hành vi hiện tại |
|---|---|
| Bảng tác vụ | Hiển thị dữ liệu trả từ `list_project_jobs` của dự án, gồm thông tin trạng thái/tiến độ/lỗi do hàm cung cấp |
| Tác vụ cần chạy lại | Chỉ liệt kê status `failed` hoặc `paused` |
| Chạy lại tác vụ | Gọi `resume_job`, sau đó dựng lại màn hình |
| Làm mới tiến độ | Gọi rerun; không có polling tự động được khai báo ở màn hình này |

**Luồng chính:** Mở bảng → xem trạng thái/lỗi → chọn job đủ điều kiện → chạy lại → làm mới để theo dõi.

**Trạng thái:** Không có job thì bảng rỗng và không có bộ chọn chạy lại. Tạm dừng từng loại lượt thực hiện ở panel nghiệp vụ. Nút chạy lại hiện chưa có try/except cục bộ trong UI; không cam kết lỗi nào cũng được trình bày thành thông báo thân thiện.

**Tiêu chí kiểm tra AC-12:** Job running/completed không được đưa vào bộ chọn chạy lại; job failed/paused có thể được chọn; thay đổi trạng thái phản ánh sau khi làm mới.

### SCR-13 — Xuất hồ sơ

**Kích hoạt:** Sidebar → Xuất hồ sơ.

**Bố cục:** Nút tạo snapshot → bộ chọn snapshot → readiness và danh sách vấn đề → JSON PRISMA/chất lượng/kiểm chéo → chọn loại hồ sơ → chuẩn bị và tải ZIP.

| Thành phần | Kiểu/hành vi | Quy tắc |
|---|---|---|
| Tạo snapshot | Nút | Chụp dữ liệu của protocol; kiểm và ghi tình trạng nguồn/PDF theo workflow |
| Snapshot | Selectbox hiển thị ngày tạo | ID xác định bộ dữ liệu dùng để kiểm và xuất |
| Trạng thái | Đủ điều kiện / Còn nội dung cần xử lý | Lấy từ `readiness(snapshot.content)` |
| Vấn đề | Mỗi vấn đề một warning | Là danh sách của snapshot đang chọn, không phải dữ liệu sống đã sửa sau đó |
| PRISMA, quality, crosscheck | JSON | Hiện tại chưa có sơ đồ PRISMA đồ họa tại màn hình |
| Loại hồ sơ | draft / official; mặc định draft | Hiển thị Bản nháp / Chính thức |
| Chuẩn bị hồ sơ | Nút | Tạo bytes ZIP; official chưa ready bị workflow từ chối |
| Tải hồ sơ | Download | Chỉ hiện khi đã chuẩn bị đúng cặp snapshot/loại hiện chọn; `slr-draft.zip` hoặc `slr-official.zip` |

**Luồng chính:** Tạo snapshot → xem vấn đề và các cổng → nếu còn thiếu, quay lại xử lý rồi tạo snapshot mới → chọn nháp/chính thức → chuẩn bị → tải ZIP.

**Cổng kiểm tra:** Nguồn chưa hoàn tất, toàn vẹn nguồn/PDF, quyết định và bằng chứng hiện hành, kiểm định giai đoạn, đủ schema, chất lượng P1–P5, kiểm chéo và bất đồng, nhận định đã duyệt, phản chứng theo protocol và yêu cầu SWT302 liên quan. Danh sách lỗi thực tế do readiness quyết định; không suy ra “đủ điều kiện” chỉ từ một KPI hoặc một lần xác nhận tay.

**Đầu ra:** ZIP có protocol, nhật ký nguồn, các tập CSV, PRISMA, bảng bằng chứng, kiểm chéo, chất lượng, tổng hợp và manifest theo triển khai `exporting.py`. Manifest giữ ID/hash snapshot, hash file, thành viên và vấn đề chưa xử lý. Không coi PDF là tệp mặc định được nhúng trong ZIP.

**Lỗi/trạng thái:** Chưa có snapshot thì chưa hiện các tùy chọn xuất. Official chưa ready hiển thị lỗi; người dùng có thể chọn draft. Đổi snapshot hoặc loại hồ sơ khiến nút tải của bộ đã chuẩn bị trước không còn hiển thị cho lựa chọn mới.

**Tiêu chí kiểm tra AC-13:** Official bị chặn khi còn vấn đề; draft vẫn có manifest ghi thiếu sót; ZIP tải xuống khớp snapshot/loại đã chọn; sửa dữ liệu sống không làm thay đổi nội dung snapshot cũ.

## 5. Ma trận trạng thái giao diện

| Tình huống | Nơi hiển thị | Xử lý hiện tại |
|---|---|---|
| Chưa có dự án | SCR-00 | Lời nhắc tạo dự án; dừng dựng phần nghiên cứu |
| Chưa duyệt protocol | SCR-01 và các mục sau Protocol | Tổng quan có hướng dẫn; các mục nghiệp vụ bị chặn bằng warning |
| Chưa có paper chính thức | SCR-04/05/07 | Thông báo chưa có paper; pilot có thể dùng nguồn thăm dò tại SCR-04 |
| Chưa có PDF/trang có chữ | SCR-05 | Cho tải/nhập PDF, nhập văn bản tay; không tự tạo quyết định nhận/loại |
| Tác vụ đang chờ/chạy/tạm dừng/lỗi | Panel tương ứng và SCR-12 | Hiện trạng thái lưu; làm mới thủ công; điều khiển theo loại lượt |
| Cần duyệt lại | SCR-01/05/11 và kiểm tra lúc lưu/xuất | Cảnh báo hoặc từ chối thao tác phụ thuộc khi đầu vào stale |
| Không có đề xuất/gói/snapshot | SCR-07/09/10/13 | Chưa dựng các bộ chọn/hành động phụ thuộc; một số vùng chỉ rỗng, không có thông báo riêng |
| Chưa chọn file | Form nhập | Những nút nhập có điều kiện file được vô hiệu hóa theo mã |
| Validation thất bại | Form/panel tương ứng | Phần lớn hiện `st.error` với thông điệp workflow; không bảo đảm tất cả ngoại lệ được bắt |
| Thành công | Form/panel tương ứng | Thông báo thành công hoặc rerun để hiển thị dữ liệu mới |

## 6. Truy vết từ màn hình tới mã xử lý

| Màn hình | UI entry | Workflow/thành phần chính |
|---|---|---|
| SCR-00 | `app.main`, sidebar tạo/chọn project | `core/store.py`: create_project, list_projects |
| SCR-01 | Nhánh Tổng quan | `stages.py`: project_overview, review_freshness |
| SCR-02 | Nhánh Protocol | `protocol.py`: suggest/save/amend/approve/import/export |
| SCR-03 | Nhánh Tìm và nhập bài | `discovery.py`, `dedup.py` |
| SCR-04 | Nhánh Sàng lọc V1; automation_panel; screening_form | `automation.py`, `screening.py` |
| SCR-05 | document_form; v2_panel; screening_form | `documents.py`, `v2.py`, `screening.py` |
| SCR-06 | snowball_panel | `snowball.py` |
| SCR-07 | bulk_extraction_panel; evidence_form | `extraction.py`, `evidence.py`, `rubric.py` |
| SCR-08 | Nhánh Kiểm chéo; crosscheck_panel | `crosscheck.py`, `critic.py` |
| SCR-09 | contribution_panel | `team_import.py` |
| SCR-10 | Nhánh Tổng hợp; synthesis_panel | `synthesis.py`, `review_notes.py`, `evidence.py` |
| SCR-11 | Nhánh Kiểm định | `stages.py`: record_review, latest_reviews, review_freshness |
| SCR-12 | Nhánh Tác vụ | `core/jobs.py`: list_project_jobs, resume_job |
| SCR-13 | Nhánh Xuất hồ sơ | `snapshot.py`, `quality.py`, `exporting.py`, `reporting.py` |

## 7. Điểm cần xác minh và yêu cầu bổ sung đề xuất

Các mục dưới đây không được coi là tính năng đã có hoặc đã nghiệm thu:

| ID | Vấn đề/yêu cầu đề xuất | Phạm vi xác minh |
|---|---|---|
| OPEN-01 | Kiểm tra toàn bộ luồng từ dự án rỗng tới gói draft và official | Hiện tài liệu dựa trên đọc mã; chưa chạy ứng dụng hoặc test hành vi |
| OPEN-02 | Kiểm tra giao diện ở 1440, 1280 và 768 px; bảng rộng và sidebar thu gọn | Chưa có xác nhận responsive bằng quan sát thực tế |
| OPEN-03 | Kiểm tra bàn phím, focus, nhãn form và thông báo với trình đọc màn hình | Không suy ra đạt accessibility chỉ từ việc dùng Streamlit |
| OPEN-04 | Cân nhắc lọc paper theo trạng thái đủ điều kiện ở V2/Bằng chứng | Hiện bộ chọn paper chung có thể cho chọn bài chưa đủ điều kiện, sau đó workflow mới chặn |
| OPEN-05 | Cân nhắc bắt lỗi cục bộ cho chạy lại job và các điều khiển còn thiếu | Hiện chưa đồng nhất xử lý ngoại lệ tại mọi nút |
| OPEN-06 | Cân nhắc hiển thị reviewer, thời điểm và ID ở những bảng đang rút gọn | Dữ liệu truy vết được lưu nhưng không phải màn hình nào cũng hiển thị đầy đủ |
| OPEN-07 | Xác minh không dùng nhầm dữ liệu tải xuống khi đổi project/protocol/snapshot | Một số nội dung chuẩn bị để tải nằm trong session state; cần kiểm luồng chuyển ngữ cảnh |
| OPEN-08 | Quyết định có cần cảnh báo rời form chưa lưu, lưu nháp riêng hoặc nút bước kế tiếp | Chưa có các hành vi này được khai báo trong mã hiện tại |

## 8. Checklist rà soát tài liệu

- [x] Bao phủ trạng thái tạo/chọn dự án và đủ 13 mục trong sidebar.
- [x] Mỗi màn hình có kích hoạt, bố cục, dữ liệu, thao tác, ràng buộc, trạng thái và tiêu chí kiểm tra.
- [x] Phân biệt thao tác con người, đề xuất AI và worker.
- [x] Phân biệt nguồn thăm dò/chính thức, dữ liệu hiện hành/cần duyệt lại và snapshot/dữ liệu sống.
- [x] Có luồng màn hình và ánh xạ về mã xử lý.
- [ ] Chạy và quan sát giao diện thực tế.
- [ ] Thực hiện AC-00 đến AC-13 và các tình huống OPEN liên quan.
- [ ] Xác nhận đặc tả với người dùng trước khi dùng làm chuẩn nghiệm thu sản phẩm.
