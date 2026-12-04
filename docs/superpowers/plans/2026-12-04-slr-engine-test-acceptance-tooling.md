# SLR Engine Test and Acceptance Tooling Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Chuẩn bị bộ công cụ, dữ liệu giả lập và mẫu ghi nhận để sau này kiểm thử, nghiệm thu toàn bộ SLR Engine trên Windows một cách an toàn và có thể lặp lại.

**Architecture:** Dùng pytest cho logic và tích hợp, Playwright với Chromium cho các thao tác thật qua giao diện Streamlit, cùng dữ liệu và dịch vụ giả lập chạy cục bộ. Tách môi trường thử khỏi dữ liệu nghiên cứu; để các lần kết nối OpenAlex, chạy Ollama thật và nghiệm thu người dùng ở giai đoạn sau, có ghi nhận kết quả riêng.

**Tech Stack:** Python >= 3.11, pytest, pytest-playwright, Chromium, Streamlit AppTest khi phù hợp, SQLite, HTTPX, PyMuPDF, PowerShell trên Windows; Ollama và OpenAlex cho lần kiểm tra thực tế sau này.

**Spec:** `docs/superpowers/specs/2026-12-04-slr-engine-mvp-design.md`; tham chiếu `docs/superpowers/plans/2026-12-04-slr-engine-mvp.md`, `docs/superpowers/plans/2026-12-04-slr-engine-progress.md`, `SLR_Multi_Agent_Architecture.md`, `week6_full.html` và `week7_full_content.md`. File đặc tả còn ghi “chờ người dùng duyệt”; hội thoại trước đó cho biết đã có đặc tả được duyệt, cần đối chiếu trước khi sửa trạng thái tài liệu.

## Global Constraints

- Máy Windows cá nhân; một người vận hành, giao diện localhost; quy trình đi qua đủ tám module và có điểm dừng để người dùng kiểm định từng giai đoạn.
- Giữ mẫu SWT302 và protocol cấu hình riêng. Nếu protocol yêu cầu kiểm chéo độc lập thì phải có người độc lập; tự kiểm của người vận hành không được ghi là kiểm độc lập.
- Trong lượt lập kế hoạch này: chỉ viết kế hoạch; không cài, chạy test, nghiệm thu, tạo việc trên GitHub, hay deploy. Các lệnh bên dưới chỉ dành cho lúc thực hiện sau này.
- Chuẩn bị công cụ và viết fixture có thể thực hiện trước; việc chạy test, xử lý kết quả, dùng dữ liệu thật và nghiệm thu chỉ bắt đầu khi người dùng yêu cầu ở bước sau.
- Không dùng thư mục dữ liệu thật hoặc API key thật trong kiểm thử giả lập. Mỗi lần chạy phải có thư mục SQLite/artifact và các tiến trình riêng, có thể dọn dẹp mà không ảnh hưởng dữ liệu thật.
- Không coi việc cài công cụ, code đã viết, số lượng test hoặc tỷ lệ coverage là bằng chứng MVP đã được nghiệm thu.
- Không gửi dữ liệu nghiên cứu riêng tư, PDF có bản quyền hay khóa truy cập lên dịch vụ ngoài. Bộ mẫu công khai phải là dữ liệu tự tạo hoặc có quyền sử dụng.

## Review Focus

1. Đường dẫn có dấu tiếng Việt/khoảng trắng, ký tự đặc biệt trong tên dự án → Task 2 và 5: môi trường riêng, UI upload/download và khôi phục.
2. Worker bị tắt ngay sau khi lưu kết quả nhưng trước khi cập nhật tiến độ → Task 3 và 6: điểm dừng có điều khiển, tiếp tục không nhân đôi hoặc mất quyết định.
3. OpenAlex lỗi/phân trang lặp, Ollama timeout/JSON sai hoặc bằng chứng không khớp → Task 3 và 6: fixture lỗi xác định, trạng thái lỗi rõ và không tự duyệt.
4. Protocol, V1 hoặc PDF thay đổi sau khi đã duyệt → Task 4 và 6: dữ liệu phụ thuộc cũ bị đánh dấu cần rà soát; bản xuất cũ giữ được nguồn gốc.
5. Thiếu abstract/PDF, DOI xung đột, reviewer bất đồng và P1 thiếu một bài → Task 4 và 6: đủ bộ mẫu kiểm đầu ra nháp, đếm PRISMA và ranh giới cổng chất lượng.

---

## Tình trạng và lựa chọn công cụ

Kiểm tra chỉ đọc tại thời điểm lập kế hoạch: `.venv` có pytest 9.2.0 và Streamlit 1.68.0; không thấy `playwright`, `pytest-playwright` và `pytest-cov` khi kiểm tra gói trong `.venv`. Có lệnh Git, Node, npm và Ollama; thư mục hiện là Git repository với các thay đổi chưa commit. Điều này không chứng minh browser của Playwright, model Ollama hoặc ứng dụng đã sẵn sàng hoạt động. Các thay đổi hiện có phải được giữ nguyên.

| Công cụ | Quyết định | Vai trò và giới hạn |
|---|---|---|
| pytest | Cần | Chạy kiểm thử Python, fixture cô lập, kiểm đầu ra và báo lỗi; đã cài trong `.venv`. |
| pytest-playwright + Chromium | Cần cho nghiệm thu UI tự động | Tự thao tác giao diện trong trình duyệt, tải file và ghi trace; cần cài Python package **và** browser tương ứng. [Tài liệu Playwright](https://playwright.dev/python/docs/intro). |
| `monkeypatch`, fake HTTP | Cần | Tái lập phản hồi, lỗi, timeout mà không gửi dữ liệu đi mạng. `monkeypatch` chỉ tác dụng trong tiến trình được patch; worker riêng cần fake service riêng. [Tài liệu pytest](https://docs.pytest.org/en/stable/how-to/monkeypatch.html). |
| Streamlit AppTest | Tùy chọn | Kiểm nhanh widget phù hợp trong tiến trình Python; không thay cho chạy browser và worker thật. [Tài liệu Streamlit](https://docs.streamlit.io/develop/concepts/app-testing/get-started). |
| pytest-cov | Tùy chọn | Hỗ trợ phát hiện vùng chưa có test; không tự chứng minh đúng nghiệp vụ. |
| Computer use đang có | Tùy chọn | Quan sát và thao tác giao diện khi nghiệm thu thủ công; không thay bộ test tự động có thể lặp lại. |
| Playwright MCP / plugin browser | Chưa cần mặc định | MCP là cách nối AI với công cụ, không phải framework test. Chỉ cân nhắc khi công cụ trình duyệt hiện có thiếu chức năng thực sự cần; kiểm tra nguồn và quyền trước khi cài. [Giới thiệu MCP](https://modelcontextprotocol.io/docs/getting-started/intro). |
| Git / GitHub Actions | Git hiện có; CI tùy chọn | Có thể lưu lịch sử local nếu người dùng muốn. GitHub, plugin GitHub và CI không cần để chuẩn bị hay nghiệm thu trên máy; chỉ cấu hình từ xa khi có yêu cầu. |

Không cài Selenium, Docker, cloud test hay thêm MCP chỉ vì chúng có sẵn; đánh giá lại khi xuất hiện nhu cầu cụ thể.

## Cấu trúc dự kiến khi thực hiện

Các đường dẫn sau là sản phẩm **dự kiến**, chưa được tạo bởi việc viết kế hoạch:

| Đường dẫn | Trách nhiệm |
|---|---|
| `pyproject.toml`, `requirements-test.lock` | Nhóm dependency test và phiên bản đã chốt; không thay lock runtime hiện có nếu chưa xác định ảnh hưởng. |
| `docs/testing/tooling.md` | Cài đặt, kiểm tra công cụ, cách cô lập dữ liệu và cách thu thập bằng chứng. |
| `tests/conftest.py`, `tests/support/` | Fixture thư mục tạm, dữ liệu, fake server và quản lý tiến trình do test tạo. |
| `tests/fixtures/slr/` | CSV/RIS/BibTeX, PDF tự tạo, dữ liệu OpenAlex/Ollama và bảng kết quả mong đợi. |
| `tests/unit/`, `tests/integration/`, `tests/e2e/` | Các kiểm thử theo tầng; không xóa hay ghi đè `tests/test_project.py`. |
| `docs/acceptance/slr-mvp-template.md` | Mẫu ma trận nghiệm thu và báo cáo chưa có kết quả. |
| `artifacts/test-runs/` | Dự kiến nơi chứa báo cáo/trace của lần chạy sau này; tránh commit dữ liệu riêng tư, cần quy tắc bỏ qua phù hợp. |

## Task 1: Chốt và chuẩn bị môi trường công cụ

**Files:** Modify `pyproject.toml`; create `requirements-test.lock`, `docs/testing/tooling.md`; bổ sung `.gitignore` nếu cần cho artifact test.

**Interfaces:** Cung cấp nhóm dependency test có tên `[project.optional-dependencies].test`; cung cấp hướng dẫn PowerShell sử dụng `.venv` hiện có và danh sách phiên bản đã chốt.

- [ ] Kiểm kê Python, pip, pytest, Streamlit, dung lượng đĩa, `requirements.lock`, trạng thái Git và các gói test bằng lệnh chỉ đọc; ghi thời điểm và phiên bản, không thay đổi các file đang làm dở.
- [ ] Khai báo `pytest`, `pytest-playwright`; thêm `pytest-cov` nếu cần báo coverage. Chốt bộ phiên bản tương thích với runtime hiện tại vào lock test riêng; chỉ cập nhật lock runtime nếu người triển khai xác nhận thay đổi là cần thiết và ghi rõ lý do.
- [ ] Cài nhóm test vào `.venv` sau khi đối chiếu dependency và tải Chromium theo [hướng dẫn Playwright](https://playwright.dev/python/docs/browsers): `.\.venv\Scripts\python.exe -m pip install -e '.[test]'` rồi `.\.venv\Scripts\python.exe -m playwright install chromium`. Trên máy sạch, cài theo lock test đã chốt. Lệnh tải browser cần mạng và dung lượng đĩa.
- [ ] Ghi cách xác nhận package/browser đã cài bằng thông tin package và vị trí cache; nếu cần chạy thử một chương trình browser thì xếp vào giai đoạn được phép chạy test, không tự coi là nghiệm thu.
- [ ] Ghi cách hoàn tác môi trường test bằng môi trường ảo riêng hoặc tài liệu tái tạo; không xóa `.venv` hiện hữu hay dữ liệu người dùng.

**Hoàn thành chuẩn bị khi:** dependency và browser có phiên bản, đường cài và điều kiện khôi phục được ghi lại. Việc chạy test vẫn chưa bắt đầu.

## Task 2: Cô lập dữ liệu và vòng đời tiến trình

**Files:** Create `tests/conftest.py`, `tests/support/processes.py`; modify `docs/testing/tooling.md`.

**Interfaces:** Fixture `isolated_data_dir(tmp_path) -> pathlib.Path` tạo thư mục thử có khoảng trắng và tiếng Việt; `SLR_ENGINE_DATA` trỏ vào thư mục này trước khi khởi động UI và worker. Helper `start_test_app(data_dir, port, env)` trả về handle của tiến trình do chính helper tạo; cleanup chỉ dừng các handle đó.

- [ ] Xác nhận UI và worker đều nhận cùng `SLR_ENGINE_DATA`; dành cổng localhost riêng, chờ trạng thái sẵn sàng có timeout và lưu stdout/stderr trong artifact của lần chạy.
- [ ] Tạo fixture SQLite/artifact độc lập theo mỗi ca; cấm trỏ tới thư mục dữ liệu mặc định của người dùng. Kiểm chứng đường dẫn có dấu/khoảng trắng khi được phép chạy test.
- [ ] Tách khởi động và dừng UI/worker, ghi PID, bảo đảm dọn tiến trình con do bộ thử tạo cả khi thất bại. Không dừng Ollama hoặc process có sẵn của người dùng.
- [ ] Thiết lập vị trí lưu screenshot, trace và log có mã lần chạy; quy định xóa/ẩn token, đường dẫn riêng tư và nội dung tài liệu trước khi chia sẻ.

**Hoàn thành chuẩn bị khi:** có fixture và hướng dẫn có thể tạo, hủy môi trường độc lập; chưa khẳng định tính đúng cho tới khi chạy kiểm thử.

## Task 3: Giả lập OpenAlex và Ollama cho cả worker

**Files:** Create `tests/support/fake_services.py`, `tests/fixtures/slr/http/`; modify các điểm gọi HTTP trong `src/slr_engine/workflow/` nếu cần, và `docs/testing/tooling.md`.

**Interfaces:** `fake_services` khởi chạy HTTP server trên `127.0.0.1` và cổng trống, trả bộ phản hồi theo fixture và ghi request; cấu hình endpoint test được truyền cho cả UI lẫn worker. Giữ mặc định sản phẩm hiện có khi không thiết lập endpoint thử.

- [ ] Liệt kê toàn bộ lời gọi OpenAlex và Ollama, gồm tags, version, generate, tìm kiếm và snowball; xác định định dạng request/response và trường cần ghi mà không lưu token.
- [ ] Thay các URL cố định bằng cấu hình endpoint tập trung nếu cần, bao gồm `automation.py`, `protocol.py`, `critic.py`, `extraction.py` và các điểm còn lại tìm được; giữ địa chỉ Ollama mặc định `http://127.0.0.1:11434`. Không dựa vào `monkeypatch` trong tiến trình test để giả lập worker riêng.
- [ ] Chuẩn bị phản hồi cố định: thành công, phân trang, trùng trang/cursor, 429/500, timeout, JSON sai, thiếu trường, model trả bằng chứng không có trong nguồn; ghi nhận thứ tự, số request và số inference đồng thời.
- [ ] Đặt chế độ giả lập với quy tắc fail-closed: endpoint chỉ được trỏ loopback, cấm truy cập host ngoài và không tiếp xúc Ollama thật; tạo điểm dừng có điều khiển sau ghi kết quả/trước ghi tiến độ để kiểm resume sau này.
- [ ] Ghi cách bật và tắt giả lập; tách nhãn `offline` khỏi kiểm thử `live` và bảo đảm kiểm thử `live` không chạy mặc định.

**Hoàn thành chuẩn bị khi:** tất cả điểm gọi của lát cắt dự kiến có đường đi giả lập, kể cả worker; nếu endpoint hiện tại chưa tách được thì ghi rõ điểm chặn, không tuyên bố cô lập hoàn toàn.

## Task 4: Bộ dữ liệu và đáp án tham chiếu

**Files:** Create `tests/fixtures/slr/README.md`, `tests/fixtures/slr/expected.json`, các file CSV/RIS/BibTeX/PDF tự tạo tương ứng.

**Interfaces:** Mỗi record có ID ổn định; `expected.json` ghi quan hệ nguồn–paper, quyết định, trạng thái PDF, bằng chứng, số đếm PRISMA và kết quả gate dự kiến. PDF mẫu có văn bản xác định và số trang rõ ràng.

- [ ] Tạo ít nhất hai nguồn có DOI trùng chắc chắn, DOI mâu thuẫn, metadata thiếu, bài thiếu abstract, bài thiếu PDF, bài qua snowball và bài xuất hiện ở nhiều nguồn; ghi xuất xứ giả lập của từng record.
- [ ] Tạo PDF nhỏ có dữ liệu định lượng, trang trống/không trích được và đoạn phản chứng; thêm một PDF hỏng hoặc không đọc được; đánh dấu mọi trường hợp là dữ liệu tổng hợp.
- [ ] Tạo nhãn V1/V2, phiếu reviewer độc lập giả lập, bất đồng và hai gói thành viên giả lập; chuẩn bị trường hợp đủ và thiếu điều kiện của SWT302, gồm P1 ở hai phía ngưỡng theo đặc tả gốc.
- [ ] Ghi đáp án mong đợi bằng phương pháp tính độc lập với code xuất báo cáo; đối chiếu quy tắc P1–P5, cách đếm nguồn và nhóm với tài liệu W6/W7 trước khi chốt giá trị. Không tự suy đoán số liệu nếu tài liệu chưa rõ.
- [ ] Ghi riêng kế hoạch bộ pilot thật: khoảng 40 bản ghi hiệu chỉnh, 60 bản ghi đánh giá độc lập và 5–10 toàn văn có quyền sử dụng; nhãn tham chiếu do người đọc xác nhận trước. Bốn ca ALCE, ARTEMIS, EVisRAG và FBV-KGQA chỉ áp dụng nếu làm Museum Paper 1 theo đặc tả.

**Hoàn thành chuẩn bị khi:** từng ca có dữ liệu đầu vào, nhãn, nguồn gốc và kết quả mong đợi; các câu hỏi phương pháp còn thiếu được ghi rõ.

## Task 5: Chuẩn bị điều khiển giao diện và bằng chứng

**Files:** Create `tests/e2e/conftest.py`, `tests/e2e/selectors.py`, `docs/testing/tooling.md` (bổ sung); sửa UI tối thiểu nếu cần cho nhãn truy cập ổn định.

**Interfaces:** Fixture `page` của pytest-playwright, `app_url` cho UI đang chạy với dữ liệu tạm; helper selector ưu tiên role và nhãn người dùng nhìn thấy. Lưu trace/screenshot khi thất bại và lưu file tải xuống vào thư mục của ca đó.

- [ ] Ghi quy trình chạy UI trên localhost với worker riêng, giới hạn thời gian chờ, xử lý rerun của Streamlit và chỉ dùng dữ liệu giả lập.
- [ ] Lập danh sách thao tác GUI: tạo dự án, protocol, nhập dữ liệu, checkpoint, duyệt V1/V2, bằng chứng, kiểm chéo, tổng hợp và tải bản nháp/chính thức. Nếu selector không ổn định, bổ sung nhãn truy cập rõ nghĩa cho người dùng trước khi dùng selector kỹ thuật.
- [ ] Xác định bằng chứng tối thiểu cho lỗi UI: bước tái hiện, log, ảnh, trace, phiên bản app/browser; kiểm nội dung nhạy cảm trước khi lưu hoặc chia sẻ.
- [ ] Chuẩn bị kiểm UI với đường dẫn có dấu và khoảng trắng, upload/download, đóng/mở lại UI, và hiển thị trạng thái đang chờ hoặc lỗi; không dùng screenshot đơn thuần để xác nhận độ đúng nghiệp vụ.
- [ ] Ghi cách kiểm thủ công có hỗ trợ computer use và trường hợp AppTest phù hợp. Không yêu cầu cài thêm Playwright MCP để chạy pytest-playwright.

**Hoàn thành chuẩn bị khi:** có cách dựng UI độc lập, danh sách thao tác, quy tắc thu bằng chứng và dọn tiến trình; chưa đánh dấu giao diện đạt.

## Task 6: Ma trận chạy test và các điểm nghiệm thu sau này

**Files:** Create `docs/acceptance/slr-mvp-template.md`; sau khi được yêu cầu kiểm thử mới tạo các ca tương ứng trong `tests/unit/`, `tests/integration/`, `tests/e2e/` và báo cáo trong `artifacts/test-runs/`.

**Interfaces:** Mỗi dòng ma trận ghi module, điều kiện đầu vào, thao tác, kết quả mong đợi, công cụ, bằng chứng, trạng thái `chưa chạy/đạt/không đạt/bị chặn`, người xác nhận và thời điểm. Không điền `đạt` chỉ từ kiểm tra tĩnh.

- [ ] Lập ma trận cho cả tám module theo đặc tả và các điểm người dùng có thể dừng/kiểm định, gồm trạng thái thiếu dữ liệu và thay đổi đầu vào downstream.
- [ ] Liệt kê ca nghiệp vụ xác định: import và gộp trùng; hai nhánh V1 và thiếu abstract; V2 thiếu/đọc lỗi PDF; snowball có provenance; bằng chứng theo trang; kiểm chéo và phân xử; phản chứng; PRISMA/CSV/gate khớp với đáp án độc lập; bản nháp và chính thức.
- [ ] Liệt kê ca hồi phục và an toàn: mất worker tại ranh giới ghi kết quả/tiến độ; retry không nhân đôi; khởi động lại với cùng dữ liệu; backup/restore vào thư mục mới; thay protocol/V1/PDF; xuất cùng snapshot và đối chiếu số liệu, nội dung và liên kết nguồn.
- [ ] Lập các lệnh chạy sau này: `.\.venv\Scripts\python.exe -m pytest tests/unit tests/integration -v` cho logic và tích hợp; `.\.venv\Scripts\python.exe -m pytest tests/e2e -v --browser chromium --tracing retain-on-failure` cho UI. Chỉ dùng sau khi các thư mục/test thực sự được tạo; mở trace theo hướng dẫn Playwright khi cần.
- [ ] Lập mục nghiệm thu môi trường thật: cài trên Windows đích, cấu hình Ollama, tạo dự án và mở lại; OpenAlex truy vấn nhỏ có kiểm soát chi phí, nhập tối thiểu một nguồn ngoài; pilot thật và truy ngược bằng chứng. Dữ liệu thật, mạng và model chỉ dùng trong lần nghiệm thu được người dùng yêu cầu, với giới hạn chi phí và quyền tài liệu đã xác định.
- [ ] Lập phép đo hiệu năng: nhập/quản lý hàng đợi khoảng 17.000 bản ghi giả; đo inference trên lô nhỏ, RAM, tốc độ, lỗi và thời gian người; so sánh hai lô tương đương thủ công/AI có ghi giới hạn mẫu và hiệu ứng học. Mức giảm 25% là mục tiêu đề xuất cần đo, không phải kết quả hiện có.
- [ ] Với SWT302, liệt kê điều kiện kiểm chéo/nhóm chưa đáp ứng và cho xuất nháp; với protocol cá nhân, ghi phương pháp đã chọn. Người vận hành đơn lẻ không giả danh người kiểm chéo độc lập.

**Hoàn thành chuẩn bị khi:** mẫu nghiệm thu có đủ điều kiện đạt, bằng chứng và các trường hợp bị chặn; tất cả kết quả thực tế vẫn để `chưa chạy`.

## Task 7: Hướng dẫn bàn giao và điểm chuyển giai đoạn

**Files:** Modify `docs/testing/tooling.md`, `docs/acceptance/slr-mvp-template.md`; chỉ sửa `docs/superpowers/plans/2026-12-04-slr-engine-progress.md` khi thực sự triển khai công cụ.

- [ ] Ghi thứ tự về sau: chuẩn bị công cụ → kiểm thử tự động ngoại tuyến → sửa lỗi và chạy lại ca liên quan → nghiệm thu GUI và quy trình thật → đo pilot/hiệu năng → rà hồ sơ và quyết định phát hành.
- [ ] Thiết lập điểm dừng sau mỗi nhóm: báo số ca chạy/đạt/thất bại/bị chặn, đường dẫn bằng chứng, lỗi còn mở và yêu cầu quyết định của người dùng trước khi tiến sang nghiệm thu hoặc phát hành.
- [ ] Phân biệt “công cụ sẵn sàng”, “test đạt”, “nghiệm thu MVP đạt” và “đã deploy”; mô tả điều kiện chứng minh cho từng trạng thái.
- [ ] Nếu sau này người dùng muốn CI: đề xuất chạy Windows GitHub Actions với dependency/browser đã chốt và dữ liệu giả, lưu artifact; xem workflow đóng gói hiện có trước khi thay đổi. Không tạo repo, issue, release hoặc deploy trong giai đoạn chuẩn bị.

**Hoàn thành chuẩn bị khi:** người dùng có hướng dẫn dễ làm theo, có thể dừng sau từng giai đoạn, và có hồ sơ để kiểm tra kết quả trước bước tiếp theo.

## Tự rà soát kế hoạch

- Toàn bộ tám module, các điểm kiểm định, resume, quyền dữ liệu, Windows, nguồn thật, chất lượng và đo hiệu quả đều có nơi ghi trong Task 4–6.
- Cần đối chiếu ngưỡng và phép đếm SWT302 với tài liệu gốc; không lấy giá trị chưa xác minh làm đáp án.
- Kiểm thử độc lập cần người khác nếu protocol yêu cầu; các gói reviewer trong bộ giả chỉ kiểm chức năng phần mềm.
- Không có kết quả cài đặt hay nghiệm thu mới trong tài liệu này; mọi mục đều là công việc về sau.
