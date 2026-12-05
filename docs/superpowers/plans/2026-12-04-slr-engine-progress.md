# Nhật ký thực thi kế hoạch SLR Engine

## Chuẩn bị công cụ test và nghiệm thu — worktree riêng

### Kết quả nghiệm thu tổng hợp tiếp theo

- Người dùng chọn tiếp tục với dữ liệu tổng hợp vì chưa có bộ nhãn/PDF thật. Lần cuối: 24/24 ca đạt, một cảnh báo pytest-playwright; báo cáo chi tiết tại `docs/acceptance/2026-12-04-synthetic-acceptance-report.md`, XML tại `artifacts/test-runs/acceptance-final-24.xml`.
- Sửa API BibTeX, xử lý checkpoint có timestamp bằng nhau và phát hiện PDF mới sau V2 UNAVAILABLE; ca GUI xuất nháp được kiểm bằng Chromium. Nhập và xếp hàng 17.000 bản ghi giả thành công trong trường hợp dữ liệu thuận lợi.
- Nghiệm thu MVP chưa hoàn tất: còn đường dẫn Windows quá dài, dữ liệu/nhãn/PDF thật, reviewer độc lập theo protocol, nghiệm thu bản cài trên máy đích, kiểm AI thật và đường xuất chính thức khi đủ gate. Chưa deploy.

- Worktree: `D:\project\slr-engine\.venv\worktrees\slr-test-tooling`; nhánh `slr-test-tooling`. Đã sao chép trạng thái chưa commit của workspace gốc vào worktree, không thay nội dung workspace gốc.
- Đã cài pytest-playwright 0.10.0, Playwright 1.65.3, pytest-cov 7.1.0 và Chromium build 1255 vào .venv gốc; pip check báo dependency phù hợp. Worktree nằm trong .venv gốc, không xóa .venv khi worktree còn tồn tại.
- Đã viết cấu hình endpoint và fixture dữ liệu/process/service giả lập, dữ liệu CSV/RIS/BibTeX/PDF và các kịch bản, cùng mẫu nghiệm thu và hướng dẫn. Đã phân tích cú pháp Python và JSON; chưa chạy ứng dụng, test hoặc nghiệm thu.
- Chưa chứng minh các fixture, tính cô lập mạng, toàn bộ luồng giả lập, các gói đóng góp, số PRISMA hay cách khôi phục worker hoạt động đúng; chưa viết các ca test nghiệp vụ và E2E. Cần làm sau khi người dùng yêu cầu chạy test. Không phát hành hoặc deploy.

Kế hoạch: docs/superpowers/plans/2026-12-04-slr-engine-mvp.md

- Task 1 đang thực hiện. Đã tạo lưu trữ SQLite và kiểm tra tạo dự án, khôi phục sau khi đóng và tách thư mục artifact.
- Kiểm thử: đặt PYTHONPATH=src, chạy .venv/Scripts/python.exe -m unittest discover -s tests -v. Kết quả 2/2 đạt ngày 04/12/2026.
- Chưa hoàn thành Task 1: giao diện Streamlit, kiểm tra tương tác thật và commit.
- Điều chỉnh: dùng Python 3.11.16 sẵn có để tạo .venv trong dự án, dùng unittest cho kiểm tra ban đầu vì pytest chưa cài được. Sau khi cài dependency cần chạy pytest theo kế hoạch.
- Workspace hiện chưa phải Git repository, nên không thể tạo worktree hoặc commit theo kế hoạch. Giữ nguyên các file gốc và ghi tiến độ trong file này.
- Ngày 04/12/2026 đã cài các dependency được khai báo trong pyproject.toml và pytest vào .venv. pip check đạt, import toàn bộ 10 thư viện trực tiếp thành công, pytest đạt 2/2. Vẫn cần xây và xác minh giao diện trước khi đánh dấu Task 1 hoàn thành.
- Nhu cầu mới của người dùng: có thể ngừng để kiểm định kết quả sau mỗi giai đoạn nghiên cứu. Cần thể hiện các điểm dừng và xác nhận này trong các task giao diện và workflow tiếp theo.

## Lượt triển khai theo yêu cầu chưa kiểm thử

- Đã viết giao diện Streamlit, lưu protocol theo phiên bản, ghi kiểm định theo giai đoạn, nhập CSV/RIS/BibTeX, tìm một trang OpenAlex, quyết định V1/V2, lưu PDF và văn bản theo trang, nhập bằng chứng có nguồn, phiếu kiểm chéo V1 và gói xuất nháp.
- Đã thêm cấu trúc hàng đợi và worker cơ bản, nhưng chưa kết nối vào tác vụ nghiên cứu hoặc phục hồi job đang chạy khi tiến trình bị ngắt.
- Chưa hoàn thiện các phần bắt buộc của kế hoạch: tìm kiếm phân trang có resume và log lỗi; khử trùng mơ hồ và phân xử; pilot và sàng lọc AI theo từng tiêu chí với quy tắc hai nhánh và duyệt theo lô; truy xuất PDF mở; snowballing; trích xuất/critic AI; kiểm chéo evidence và gộp đóng góp nhóm; snapshot bất biến, P1–P5, PRISMA, tổng hợp có phản chứng và gói chính thức; packaging/release.
- Điểm kiểm định đã được lưu trong cơ sở dữ liệu nhưng chưa tự chặn các bước phụ thuộc hoặc tự đánh dấu dữ liệu hạ nguồn cần rà lại. Không xem trạng thái đó là xác nhận toàn vẹn.
- Theo yêu cầu người dùng, chưa chạy kiểm thử hay nghiệm thu các thay đổi trong lượt này. Cần kiểm thử và sửa trước khi sử dụng các kết quả cho nghiên cứu chính thức.

## Tiếp tục triển khai

- Đã viết hàng đợi worker chạy riêng, theo dõi lượt OpenAlex và cursor, tạm dừng/tiếp tục, cùng phần chốt tập V1 và pilot gắn protocol/model/prompt.
- Đã viết các nhánh tiêu chí V1, nhãn tham chiếu pilot, đề xuất riêng và duyệt theo lô; bổ sung gợi ý protocol, PICO và sửa phiên bản.
- Đã viết lưu seed và nhập một lượt snowball theo mỗi hướng, hàng đợi gợi ý bằng chứng theo đoạn PDF, critic, phiếu kiểm chéo bằng chứng, phân xử và màn hình tương ứng.
- Đã viết lưu snapshot, đếm nhánh PRISMA, kiểm tra trạng thái P1–P5 và gói xuất theo snapshot. Quyết định V2 mới lưu tham chiếu V1 và PDF; bản trước đó cần được duyệt lại.
- Đã viết danh sách ứng viên trùng và thao tác phân xử có lưu dấu vết. Chưa có khử trùng mờ, gộp dữ liệu nhóm, truy xuất PDF mở, sàng lọc V2 bằng model, tạo truy vấn phản chứng và tổng hợp AI, bộ đóng gói/release cùng các chi tiết nghiệm thu còn lại.
- Những phần đã viết trong lượt này chưa được chạy test hoặc nghiệm thu theo yêu cầu người dùng. Cần rà lại các điều kiện tính PRISMA, gate và liên kết nguồn trước khi sử dụng chính thức.
- Bổ sung trong lượt tiếp tục: hàng đợi trích xuất theo trang, critic và phân xử; nhập/xuất gói đóng góp và ghi nhận phân xử; ghi nguồn PDF nhập/tải; phân xử DOI mơ hồ; khóa tập V1 và lưu quan hệ V1/PDF cho V2. Các thay đổi vẫn chưa được chạy test.
- Còn mở: sàng lọc V2 bằng model với toàn văn; truy xuất trích dẫn OpenAlex theo hai hướng; các yêu cầu môn học chi tiết cho rubric/gap và nhóm; đánh giá pilot theo protocol thay vì ngưỡng cố định; màn hình và logic theo dõi đầy đủ job lỗi; đóng gói Windows và tài liệu phát hành; rà soát tính toàn vẹn dữ liệu, đồng thời chưa nghiệm thu.
- Tiếp tục: đã viết worker đọc V2 theo từng đoạn toàn văn, lưu kết quả theo trang và yêu cầu dẫn chứng toàn văn khi duyệt V2. Đã viết truy xuất OpenAlex theo backward/forward có cursor và dừng/tiếp tục; seed trên 200 trích dẫn cần nhập danh sách đã lọc thủ công. Thêm hỗ trợ OPENALEX_API_KEY qua header theo tài liệu OpenAlex. Các phần mới chưa được test.
- Còn mở: hoàn thiện rubric/gap và tổng hợp AI có phản chứng, điều kiện pilot theo protocol, số đếm/đối soát nhóm và các trường hợp stale, job lỗi và truy xuất nguồn, đóng gói Windows và tài liệu phát hành. Các lần sửa này chưa thay thế nghiệm thu hoặc chứng minh tính đúng đắn.

## Lượt dựng tiếp theo

- Đã viết ngưỡng pilot và kiểm chéo theo protocol, phiếu pilot mù, bộ tổng hợp AI theo snapshot, các truy vấn phản chứng đề xuất, bản đồ PICO và lưu gap có bằng chứng.
- Đã bổ sung đánh dấu do reviewer xác nhận kết quả số và metric cụ thể cho P3/P5, các báo cáo Markdown, nguồn gốc khử trùng, phát hiện ứng viên tên gần giống và số nhóm theo đóng góp đã nhập.
- Đã thêm hạn mức OpenAlex, theo dõi tác vụ, lease Ollama cho một tác vụ, khôi phục tác vụ của worker đã dừng, script sao lưu/khôi phục và gói ZIP Windows. Đã chuẩn bị workflow GitHub thủ công chỉ đóng gói, chưa chạy.
- Cần tiếp tục rà soát các đường đi end-to-end và hoàn thiện hợp đồng dữ liệu tại những nơi thay đổi cùng nhau, đặc biệt đóng góp nhóm, tính PRISMA và tính bất biến của snapshot. Chưa chạy test hoặc nghiệm thu theo yêu cầu.

## Bổ sung sau lượt dựng tiếp theo

- Đã bổ sung rubric W7, gộp số theo thành viên và nguồn, bộ lọc P/I cho snowballing qua OpenAlex, cùng thông tin model/prompt trong các lượt tổng hợp.
- Đã bổ sung kiểm tra hash của PDF khi dùng nguồn và khi tạo snapshot; PDF bị thiếu hoặc thay đổi được đánh dấu để duyệt lại thay vì tiếp tục dùng văn bản đã lưu.
- Đã bổ sung tạm dừng và tiếp tục lượt tổng hợp, hiện job tổng hợp trong màn hình tác vụ và dùng chung lease model giữa thao tác trên giao diện với worker.
- Pilot mới yêu cầu lưu và khóa toàn bộ nhãn tham chiếu trước khi xếp hàng suy luận; chỉ lượt V1 toàn bộ cho phép duyệt đề xuất theo lô. Nhập đóng góp đã được nối vào cùng transaction với dữ liệu nguồn.
- Điều kiện SWT302 kiểm tra tối thiểu ba thành viên và seed cho từng người; trường hợp nghiên cứu độc lập có thể chọn protocol tùy chỉnh hoặc xuất bản nháp.
- Bổ sung lọc năm xuất bản khi truy vấn OpenAlex, ghi bộ lọc vào nhật ký và báo lượt tìm chưa hoàn tất nếu API báo timeout. Phiếu kiểm chéo bằng chứng không lấy hoặc chấp nhận giá trị gắn với PDF/V2 đã thay đổi.
- Bổ sung phạm vi thăm dò và chính thức cho các lượt tìm/nhập. Tập V1 chính thức và snapshot xuất chọn các nguồn chính thức; nguồn thăm dò có thể dùng để chọn mẫu pilot.
- Gói xuất ghi thêm hash và nguồn gốc PDF, phiếu kiểm chéo bằng chứng; worker đối chiếu lại prompt và cấu hình pilot trước khi xử lý, và phiên bản schema dữ liệu được nâng lên 3.
- Giao diện trích xuất đã có lựa chọn đưa nhiều paper đã nhận vào hàng đợi, với hướng dẫn dùng 2–3 paper để hiệu chỉnh trước khi chạy phần còn lại.
- Bổ sung tác vụ AI so sánh các gợi ý từ nhiều lô, giữ ID bằng chứng được phép và log đầu vào/model/prompt; nhận định cuối vẫn cần người dùng duyệt.
- Đã bổ sung hướng dẫn thao tác từ protocol đến xuất hồ sơ, và giảm việc duyệt lại toàn bộ danh sách nguồn khi tổng hợp số liệu theo thành viên.
- Rà soát tĩnh cú pháp Python và tham chiếu import nội bộ không phát hiện lỗi; đây không phải test hành vi hay nghiệm thu. Chưa chạy test, ứng dụng thực tế, đóng gói thử hoặc deploy theo yêu cầu hiện tại.

## Bổ sung tiếp theo

- Protocol tùy chỉnh kiểm tra đủ các trường bằng chứng đã khai báo trước khi xuất chính thức.
- Cho phép nhập văn bản trang thủ công khi PDF không có lớp chữ hoặc bộ đọc gặp lỗi: lưu người xác nhận, hash văn bản, nguồn PDF và trạng thái xác định số trang trong phiên bản tài liệu mới. Giao diện và gói xuất phân biệt bản chép thủ công; các trang chưa có văn bản được báo riêng.
- Bổ sung trao đổi protocol đã duyệt qua JSON có kiểm tra hash. Gói đóng góp giữ metadata cần thiết và cờ xác nhận kết quả số/metric; bằng chứng hiện hành được chọn theo phiên bản thay vì xuất toàn bộ lịch sử cũ.
- Chuẩn hóa năm xuất bản trước khi khử trùng và dùng chỉ mục tiêu đề khi đối chiếu bài không DOI. Giao diện protocol có thể nạp bản đã duyệt để sửa hoặc đưa gợi ý AI vào biểu mẫu; cũng hỗ trợ truy vấn riêng theo nguồn.
- Quyết định V2 cho phép chỉ rõ trang chứa đoạn dẫn và giữ trang khi trao đổi đóng góp; mẫu tùy chỉnh được đặt đầu danh sách cho người làm độc lập. Phiên bản schema dữ liệu hiện là 7.
- PRISMA và CSV 03 dùng các quyết định V2 hiện hành; PDF mới đính kèm không tự được tính là đã đọc, và quyết định cũ do đổi V1/PDF được đưa về trạng thái cần duyệt. Mẫu SWT302 giữ cả dòng nhận và loại sau đọc; protocol tùy chỉnh có CSV nhận cuối và file audit đầy đủ.
- Thêm ghi chú có reviewer về phạm vi và hạn chế của review, lưu phiên bản trong snapshot và báo cáo; nhật ký tìm kiếm có bảng snowballing theo seed và hướng. Phiên bản schema dữ liệu là 8.
- Nếu có PDF mới sau quyết định “không truy xuất được”, quyết định V2 được đánh dấu cần duyệt lại. Các mốc kiểm định downstream cũng theo dõi thay đổi từ tìm kiếm và các quyết định đầu vào.
- Quyết định V1 duyệt theo lô được liên kết trực tiếp với đề xuất AI; nhận định duyệt từ gợi ý được lưu cùng thay đổi trạng thái trong một transaction và giữ liên kết tới gợi ý. Phiên bản schema dữ liệu là 10.
- Bằng chứng duyệt từ đề xuất AI được liên kết với đề xuất và ghi trạng thái trong cùng transaction; có thể xác nhận metric/kết quả số khi duyệt. Gợi ý V2 báo Unsure khi còn trang không có văn bản hoặc chưa xác định tổng số trang. Phiên bản schema dữ liệu là 11.
- Lượt trích xuất mới gắn với quyết định V2 đã duyệt; khi V2 thay đổi, tác vụ và đề xuất cũ cần được tạo lại. Màn hình tóm tắt V2 cũng kiểm tra lại V1 và PDF đầu vào. Phiên bản schema dữ liệu là 12.
- Nguồn trùng có thể bổ sung metadata còn thiếu trước khi chốt hoặc duyệt, có lưu bản ghi nguồn và lịch sử thay đổi; metadata từ lượt thăm dò được thay bằng metadata nguồn chính thức khi lần đầu đưa bài vào tập chính thức. Việc chốt đầu vào V1 dùng transaction nhất quán; snapshot kết thúc lượt đọc trước khi ghi để tránh xung đột nâng cấp transaction. Phiên bản schema dữ liệu là 13.

## Rà soát và nối luồng tiếp theo

- Bổ sung tổng quan theo protocol với số bài chờ và trạng thái kiểm định; thêm chỉ mục cho nguồn, quyết định, bằng chứng và hàng đợi. Danh sách sàng lọc được giới hạn vào nguồn chính thức của protocol; tập thăm dò vẫn có thể dùng cho pilot.
- Giao diện hiển thị lịch sử quyết định V1/V2. Seed được gắn với quyết định V2 và PICO tương ứng; khi đầu vào thay đổi, người dùng có thể xác nhận lại seed với lý do. Mẫu SWT302 không dùng paper chỉ xuất hiện qua snowballing làm seed vòng tiếp theo. Schema dữ liệu là 15.
- Sửa liên kết pilot: pilot thăm dò đã duyệt có thể mở lượt V1 chính thức cùng protocol, model, prompt và cấu hình; lượt chính thức lưu ID pilot làm căn cứ. Schema dữ liệu là 16.
- Khi phân xử gộp trùng, các ứng viên liên quan được chuyển sang paper giữ lại và các đóng góp còn chờ được cập nhật theo paper đó. Nguồn thăm dò không tự bổ sung metadata cho paper đã có nguồn chính thức.
- Mẫu kiểm chéo V1 SWT302 được yêu cầu có cả nhóm giữ và loại khi cả hai tồn tại; phiếu bằng chứng kiểm tra PICO V2 hiện hành. Snapshot chỉ giữ các lượt V2/trích xuất gắn với paper chính thức của protocol.
- Khi phục hồi trang OpenAlex hoặc snowballing đã lưu, dùng lại đúng bytes nguồn và số bản ghi đã tạo thay vì gọi API lấy trang mới; nguồn mới lưu SHA-256. Snapshot kiểm tra toàn vẹn nguồn và hỗ trợ xác nhận hash nguồn cũ bằng hash đối chiếu độc lập. Tạm dừng tìm kiếm được giữ nguyên nếu yêu cầu đang chạy gặp lỗi. Schema dữ liệu là 18.
- Chỉ rà cú pháp tĩnh; chưa chạy test, nghiệm thu hoặc deploy theo yêu cầu.
- Chưa kiểm thử, nghiệm thu hoặc chạy ứng dụng theo yêu cầu người dùng; phân tích cú pháp tĩnh không xác nhận tính đúng đắn của luồng xử lý.
- Các ghi chú thiếu chức năng ở những mục trước là trạng thái tại thời điểm ghi, không phải danh sách hiện hành. Vẫn cần rà soát kết nối và tính đúng đắn của các chức năng trước khi kết luận hoàn thành; theo yêu cầu chưa thực hiện test hay nghiệm thu.
