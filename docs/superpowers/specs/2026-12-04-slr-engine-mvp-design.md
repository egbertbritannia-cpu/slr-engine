# Đặc tả MVP SLR Engine

Trạng thái: chờ người dùng duyệt.

## Mục tiêu và phạm vi

Một nhà nghiên cứu mới có thể nhập đề tài hoặc câu hỏi nghiên cứu (RQ), đi qua các bước của một tổng quan tài liệu có hệ thống (SLR), rồi xuất hồ sơ và bản tổng hợp theo từng RQ để viết paper. Một người vận hành ứng dụng trên Windows qua trình duyệt. Người kiểm chéo độc lập, khi protocol yêu cầu, nhận và trả phiếu đánh giá qua file.

| Quyết định đã thống nhất | Phạm vi |
|---|---|
| Người dùng | Một người quản lý dự án trên máy cá nhân |
| Cách dùng | Một ứng dụng hướng dẫn toàn bộ quy trình, với một màn hình cho mỗi nhóm bước |
| Đầu ra | Hồ sơ SLR, bảng bằng chứng và tổng hợp theo từng RQ để người dùng viết paper |
| Sàng lọc | Người dùng duyệt theo lô ở V1, duyệt từng bài ở V2 |
| Phương pháp | Mẫu SWT302 W6–W7 và protocol có thể cấu hình cho đề tài khác |
| Triển khai | Cài trên Windows và mở trong trình duyệt trên cùng máy |

Bản đầu hỗ trợ tổng hợp định tính có cấu trúc. Soạn bản thảo paper, meta-analysis, tài khoản nhóm, đồng bộ trực tuyến, LitLens và xử lý OCR tự động nằm ngoài phạm vi. Mọi lỗi tải, thiếu dữ liệu, bất đồng, và thay đổi tiêu chí phải hiện trên hồ sơ. Số liệu và luận điểm trong gói chính thức phải lần được về bản ghi hoặc bằng chứng đã duyệt.

## Các phương án đã cân nhắc

| Phương án | Lợi ích | Đánh đổi |
|---|---|---|
| Ứng dụng hướng dẫn trọn quy trình | Một nơi để thao tác từ lập protocol đến xuất hồ sơ. Người mới theo dõi được việc cần làm và lý do một bước đang chờ. | Cần giao diện tối thiểu cho mọi bước. |
| PowerShell chạy tác vụ, trình duyệt dùng để duyệt | Có thể đưa engine vào sử dụng sớm và thao tác bằng lệnh. | Người dùng chuyển giữa hai giao diện và tự theo dõi các lệnh. |
| Ứng dụng điều phối, bảng tính dùng để duyệt | Tận dụng được các thao tác CSV quen thuộc. | Phát sinh vòng xuất và nhập file cho công việc duyệt thường ngày. |

Người dùng chọn phương án đầu tiên để thực hiện xuyên suốt một đề tài trong cùng ứng dụng. Nhập và xuất file vẫn phục vụ dữ liệu từ thư viện, kiểm chéo ngoài ứng dụng và bàn giao hồ sơ.

## Luồng sử dụng

Giao diện mở vào trang dự án. Mỗi bước hiển thị đầu vào, việc cần người dùng quyết định, số bản ghi đang chờ và điều kiện để đi tiếp. Có thể quay lại xem dữ liệu và lịch sử quyết định. Việc đổi quyết định đã duyệt tạo một bản ghi sửa đổi. Khi đầu vào thay đổi, phần phụ thuộc được đánh dấu cần chạy lại và các lượt xuất trước vẫn xem được.

> Dự án → Đề tài và protocol → Tìm và nhập bài → Lọc V1 → Đọc toàn văn V2 → Tìm theo trích dẫn → Bảng bằng chứng → Kiểm chéo, tổng hợp và xuất

| Module | Công cụ làm | Người dùng quyết định và đầu ra |
|---|---|---|
| 1. Đề tài và protocol | Từ đề tài hoặc RQ, gợi ý câu hỏi, PICO hoặc các thành phần tương ứng, từ khóa, truy vấn từng nguồn và tiêu chí chọn/loại. Kiểm tra các trường bắt buộc. | Điền hoặc sửa RQ, nguồn, khoảng thời gian, tiêu chí, quy tắc pilot, kiểm chéo, trích xuất và tổng hợp. Khóa một phiên bản trước lượt tìm kiếm chính thức. Thay đổi có lý do, phiên bản và thông tin về các bước cần thực hiện lại. |
| 2. Tìm và nhập bài | Một kết nối OpenAlex và nhập bản xuất CSV, RIS hoặc BibTeX từ nguồn khác. Lưu truy vấn gốc và truy vấn thực thi, ngày, bộ lọc, số khớp nếu có, số thực nhận, bản xuất gốc và trạng thái hoàn tất từng nguồn. Chuẩn hóa, gộp các bản ghi trùng chắc chắn và giữ liên kết về mọi bản ghi nguồn. | Đối chiếu các nguồn chưa hoàn tất, quyết định với trường hợp DOI mâu thuẫn hoặc phiên bản mơ hồ. Xác nhận tập đầu vào V1. Có thể nhập kết quả thăm dò mang nhãn riêng để pilot. |
| 3. V1 theo tiêu đề và abstract | Model đánh giá từng tiêu chí bằng nhãn có/không/chưa đủ thông tin và dẫn đoạn gốc. Quy tắc theo protocol tính nhãn đề xuất Include, Exclude hoặc Unsure. Nếu thiếu abstract, mặc định đề xuất Unsure. Pilot hiện phân bố nhãn, lỗi loại nhầm, lỗi chứng cứ và tốc độ. | Duyệt pilot trước khi mở lượt tự động cho tập thật. Xác nhận đề xuất rõ theo lô sau khi xem lý do và căn cứ từng dòng trong lô. Các ca thiếu dữ liệu, sát phạm vi, mâu thuẫn hoặc chứng cứ không hợp lệ được xem riêng. Include và Unsure đi tiếp V2. |
| 4. V2 theo toàn văn | Tìm bản mở qua metadata khi có, cho nhập PDF có quyền sử dụng, tách văn bản theo trang và đề xuất nhãn kèm tiêu chí, trang và đoạn dẫn. Báo riêng PDF chưa lấy được hoặc chưa đọc được. | Đọc và duyệt từng bài. Ghi lý do loại hoặc trạng thái không truy xuất được. Bài chưa có toàn văn chỉ được đóng ở trạng thái không truy xuất được sau khi người dùng xác nhận, và có số đếm riêng. |
| 5. Tìm theo trích dẫn | Gợi ý seed từ tập V2 đã duyệt. Lấy bài được trích dẫn và bài trích seed qua nguồn hỗ trợ hoặc nhận danh sách nhập tay. Khử trùng chung, giữ seed, hướng, số lượt và nguồn gốc. | Duyệt seed và phạm vi. Mẫu SWT302 chạy một lượt theo mỗi hướng. Bản ghi mới phải qua V1 và V2 theo cùng protocol. |
| 6. Bảng bằng chứng | Từ PDF của các bài đã nhận, đề xuất các giá trị và chỉ tới bài, trang, đoạn hoặc bảng/hình. Phân biệt metric, đơn vị, dataset, đối chứng, điều kiện và kết quả. Kiểm cấu trúc và vị trí dẫn, đánh dấu giá trị mâu thuẫn hoặc chưa tìm thấy. | Duyệt giá trị, sửa có căn cứ hoặc xác nhận N/A khi bài thiếu dữ liệu. Có thể nhập bằng chứng thủ công khi bộ tách PDF gặp lỗi, kèm nguồn kiểm tra. Mẫu W7 có 10 cột; protocol riêng cho phép cấu hình tên và kiểu trường từ danh sách hỗ trợ. |
| 7. Kiểm chéo và phân xử | Tạo mẫu có seed tái lập. Phiếu V1 không lộ quyết định, lý do hay đề xuất ban đầu. Nhận nhãn V1 độc lập và kết quả đối chiếu từng ô bằng chứng. Tính bất đồng và lưu lịch sử phân xử. | Gửi phiếu kiểm chéo, nhập kết quả, xem và xử lý bất đồng. Ứng dụng cho phép thực hiện bước này ngay khi có kết quả V1 hoặc bằng chứng tương ứng. |
| 8. Tổng hợp và xuất | Tính PRISMA từ snapshot quyết định. Chạy cổng chất lượng đã quy định. Tạo bản đồ bằng chứng theo RQ và gợi ý tổng hợp, phản chứng, hạn chế, khoảng trống và tính khả thi dựa trên dữ liệu đã duyệt. | Duyệt nhận định theo từng RQ và truy ngược về nguồn. Chốt gói chính thức khi đủ điều kiện. Có thể xuất bản nháp ghi rõ việc đang chờ, nguồn chưa hoàn tất và cổng chưa đạt. |

### Các quy tắc ảnh hưởng đến quyết định

- Tiêu chí bắt buộc, các nhánh đủ điều kiện và lý do loại được khai báo khi lập protocol. Các nhánh được đánh giá riêng. Với Museum Paper 1, đây là nhánh QA bảo tàng/di sản và nhánh đối chiếu phương pháp. Khi thông tin chưa đủ để đánh giá một nhánh có thể giữ bài, đề xuất là Unsure. Một lỗi đọc nguồn, đầu ra sai cấu trúc hay trích dẫn không khớp đưa bản ghi về hàng đợi duyệt. Quy tắc xác định như khử trùng và kiểm số đếm do chương trình thực hiện.
- Runner chỉ mở lượt V1 tự động trên tập thật khi người dùng xác nhận pilot đạt tiêu chí đã định trong protocol. Lượt đã chạy được lưu từng bản ghi. Đổi protocol, model hoặc prompt tạo phiên bản lượt chạy mới. Nhãn model, nhãn người dùng duyệt và nhãn kiểm chéo được lưu riêng.
- Mẫu SWT302 kết hợp luồng W6 với các yêu cầu W7 đã cập nhật. Kiểm chéo mù khoảng 20% record V1, gồm cả giữ và loại, và kiểm ít nhất 20% số bài trong bảng bằng chứng, làm tròn lên, tối thiểu ba nếu đủ. Cổng P1–P5 đánh giá bảng bằng chứng đã gộp. Cách tính số liệu theo nguồn, thành viên và nhánh snowballing cần đối chiếu với mẫu môn học gốc.
- Mẫu SWT302 giữ các yêu cầu môn học, kể cả điều kiện về nguồn, thành viên và kiểm chéo. Người dùng có thể nhập phiếu kiểm hoặc gói đóng góp của thành viên theo mẫu file của ứng dụng. Gói đóng góp gồm định danh thành viên, nguồn, phiên bản protocol, các bản ghi gốc, quyết định đã duyệt, bằng chứng và vị trí nguồn. Ứng dụng kiểm tra gói trước khi nhập, giữ dấu vết từng thành viên, phát hiện trùng hoặc bất đồng giữa gói để người dùng phân xử và tính PRISMA nhóm từ dữ liệu đã gộp. Việc này thực hiện trên cùng máy và không yêu cầu thành viên có tài khoản. Khi làm độc lập và thiếu điều kiện của môn học, ứng dụng báo điều kiện còn thiếu và cho xuất nháp. Protocol riêng cho phép thiết lập mức kiểm chéo và cổng chất lượng phù hợp với đề tài, đồng thời ghi rõ phương pháp đã dùng trong báo cáo.
- Tìm phản chứng bổ sung được ghi như một lượt tìm có truy vấn và nguồn. Nếu bản ghi bổ sung được dùng làm bằng chứng của SLR, bản ghi phải qua sàng lọc và lưu provenance theo protocol. Mỗi nhận định tổng hợp được duyệt có RQ liên quan, các bài hỗ trợ hoặc trái chiều và đường dẫn về bằng chứng. Khoảng trống chỉ được diễn giải trong phạm vi dữ liệu đã tìm.

## Hồ sơ đầu ra

Mỗi lượt xuất có ngày, loại bản nháp/chính thức, phiên bản protocol và mã snapshot. Gói gồm protocol và nhật ký truy vấn, CSV 01 tập bản ghi, CSV 02 sau V1 và CSV 03 nhận cuối, PRISMA chính và nhánh trích dẫn, bảng bằng chứng, báo cáo kiểm chéo và cổng chất lượng, bản đồ và bản tổng hợp theo từng RQ, cùng manifest liên kết các file và các lượt xử lý. Mẫu SWT302 dùng tên cột và mẫu báo cáo theo hướng dẫn môn học. Gói mặc định lưu định danh và vị trí nguồn, còn PDF được giữ trong thư mục dự án theo quyền sử dụng.

## Thiết kế kỹ thuật đề xuất

Python điều phối các bước và hàng đợi, SQLite lưu project, bản ghi nguồn, paper gộp, protocol, quyết định, bằng chứng và log. PDF và bản xuất gốc lưu riêng theo project. Tác vụ dài chạy độc lập với tab trình duyệt, lưu tiến độ theo đơn vị xử lý và có thể tiếp tục khi ứng dụng khởi động lại. Bốn vai trò AI trong tài liệu kiến trúc có thể dùng chung một model Ollama đã cấu hình. Bộ xử lý PDF, bộ kiểm đầu ra và các kết nối tìm kiếm là những thành phần có thể thay thế.

Đề xuất dùng giao diện web local và Streamlit là lựa chọn ban đầu để triển khai, với cơ chế chạy tác vụ ngoài phiên giao diện. Người triển khai quyết định thư viện giao diện cuối cùng, đóng gói Windows và công cụ kiểm thử theo các kịch bản bên dưới. Cấu hình sử dụng một model tại một thời điểm theo mặc định. Chọn model, prompt và cấu hình theo kết quả đo trên máy nghiệm thu. Inference chạy trên máy và giao diện chỉ lắng nghe localhost. Kết nối mạng phục vụ nguồn tìm kiếm và truy xuất tài liệu được cấu hình.

## Nghiệm thu và phát hành

| Điều cần chứng minh | Kịch bản và điều kiện đạt |
|---|---|
| Cài và mở trên Windows | Với bản phát hành và tài liệu cài đặt, cài trên máy Windows đích, cấu hình Ollama, mở giao diện localhost, tạo dự án, đóng rồi mở lại và thấy dữ liệu đã lưu. Tài liệu mô tả cách kiểm thành phần còn thiếu, nơi lưu dữ liệu, backup, restore và nâng cấp. |
| Hoàn thành quy trình từ đầu đến cuối | Chạy một lát cắt Museum Paper 1 có kiểm soát và một bộ dữ liệu kiểm thử có kết quả biết trước. Dữ liệu kiểm thử bao phủ nhiều nguồn, DOI trùng, bài thiếu abstract, thiếu PDF, trích dẫn bổ sung và bất đồng reviewer. Đi qua đủ tám module và kiểm tra cả đường xuất nháp lẫn đường xuất chính thức. |
| Tìm được và giữ đúng hồ sơ nguồn | Thử kết nối OpenAlex với truy vấn nhỏ đã duyệt, nhập ít nhất một bản xuất ngoài OpenAlex và kiểm tra một nguồn thất bại. Thử nhập hai gói thành viên có bài trùng và bằng chứng bất đồng, rồi phân xử và kiểm số đếm nhóm. Mỗi bản ghi tra được về nguồn. PRISMA, CSV, danh sách hồ sơ chưa lấy được và bảng bằng chứng đối soát chính xác trong bộ kiểm thử. |
| Bảo toàn quyết định nghiên cứu | Xác nhận ứng dụng giữ riêng đề xuất AI và nhãn đã duyệt, mở đúng hàng đợi xem riêng, buộc duyệt từng bài V2 và ghi người, thời điểm, lý do khi sửa. Xác nhận phiếu V1 độc lập không lộ nhãn, và các điều kiện còn thiếu hiện đúng trên bản nháp. |
| Đánh giá chất lượng sàng lọc | Có tập pilot hiệu chỉnh và tập đánh giá giữ riêng với nhãn tham chiếu đã được người đọc xác nhận, gồm bài cùng miền, phương pháp ngoài miền, trường hợp rõ ngoài phạm vi và thiếu abstract. Báo số lượng từng nhóm, lỗi loại nhầm, recall của nhóm chuyển V2, thời gian và lỗi vận hành. Đề xuất tiêu chí mở lượt lớn cho pilot Museum là giữ toàn bộ ca tham chiếu cần chuyển V2 trong tập đánh giá. ALCE, ARTEMIS, EVisRAG và FBV-KGQA là ca kiểm hồi quy riêng, dùng nhãn được người đọc xác nhận trước. Kết quả trên mẫu không suy rộng thành bảo đảm cho toàn bộ tập. |
| Xác minh bằng chứng và tổng hợp | Chọn mẫu các giá trị số, hạn chế và luận điểm tổng hợp, truy ngược từ báo cáo tới paper và vị trí nguồn. Kiểm một trường hợp nguồn PDF hoặc parser bị lỗi và một trường hợp có phản chứng. Xác nhận hệ thống ghi trạng thái thiếu thay vì tự điền dữ liệu. |
| Chạy tiếp và tái lập hồ sơ | Tắt ứng dụng giữa một lô, mở lại và tiếp tục mà không nhân đôi quyết định hay làm mất công việc đã lưu. Xuất lại từ cùng snapshot cho cùng số đếm, bản ghi và bằng chứng. |
| Đo thời gian tiết kiệm | So sánh thời gian thao tác của người dùng trên hai lô tương đương theo một quy trình thực hiện thủ công đã ghi lại. Đo riêng thời gian máy, số bài/giờ, thời gian duyệt và các lỗi loại nhầm. Đề xuất mục tiêu nghiệm thu giảm ít nhất 25% tổng thời gian thao tác của người dùng ở V1 và trích xuất cộng lại, đồng thời báo riêng từng bước. Đây là mục tiêu cần duyệt và đo. Báo riêng nếu mẫu nhỏ hoặc có hiệu ứng học giữa hai lượt. |

Quy mô nghiệm thu đề xuất gồm khoảng 40 bản ghi để hiệu chỉnh V1, 60 bản ghi riêng để đánh giá và 5–10 toàn văn thật để kiểm quy trình đọc, trích xuất và tổng hợp. Bộ kiểm thử có kết quả biết trước cần có dữ liệu đủ để thử cả trường hợp đạt và chưa đạt P1 của SWT302. Kiểm tra năng lực nhập và quản lý hàng đợi ở quy mô khoảng 17.000 bản ghi bằng snapshot đã có hoặc dữ liệu kiểm thử. Suy luận được đo trên lô thực tế nhỏ để báo tốc độ, RAM và thời gian ước tính ở quy mô lớn. Lượt suy luận toàn bộ 16.609 bản ghi Museum là một lượt nghiên cứu sau khi pilot đạt tiêu chí của dự án.

Đích phát hành là gói cài hoặc gói chạy được trên Windows, hướng dẫn sử dụng và hồ sơ nghiệm thu. Dự kiến phân phối qua GitHub Releases của dự án khi bản dựng đạt nghiệm thu. Lộ trình triển khai có thể tăng dần từ protocol và dữ liệu, qua sàng lọc và bằng chứng, đến tổng hợp. Một bản chỉ chạy đến V1 là mốc nội bộ; nghiệm thu MVP bao phủ từ đề tài đến gói đầu ra.

## Tài liệu đối chiếu

- [Kiến trúc SLR](../../architecture/SLR_Multi_Agent_Architecture.md)
- [SWT302 Week 6](../../../references/coursework/week6_full.html)
- [SWT302 Week 7](../../../references/coursework/week7_full.html)
- [Nội dung Week 7 dạng Markdown](../../../references/coursework/week7_full_content.md)
