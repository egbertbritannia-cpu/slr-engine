> Cấu trúc hiện hành sau tổ chức lại: mã chuẩn ở repo chính, chạy `.venv/Scripts/python.exe -m pytest tests -p no:cacheprovider`. Test unit ở `tests/unit/`, AI ở `tests/integration/ai/`, core ở `tests/integration/core/`. Phần bên dưới ghi lại bối cảnh chuẩn bị worktree trước đây; không dùng đường dẫn worktree đó làm mặc định cho main. Giữ nguyên `.venv` và worktree khôi phục còn trong đó.

# Công cụ chuẩn bị test và nghiệm thu

## Trạng thái

**Cập nhật sau nghiệm thu tổng hợp:** xem `docs/acceptance/2026-12-04-synthetic-acceptance-report.md` để biết các ca đã chạy, các sửa đổi và phần chưa đạt. Đoạn ghi ngày bên dưới phản ánh thời điểm chuẩn bị ban đầu.

Ngày 04/12/2026: đã cài Python 3.11.16, pytest 9.2.0, pytest-playwright 0.10.0, Playwright 1.65.3, pytest-cov 7.1.0 và Chromium 159.0.8154.6 (Playwright build 1255). Pip check báo không có dependency xung đột tại thời điểm cài. **Chưa chạy test, browser, ứng dụng hay nghiệm thu.** Bản công cụ và bộ giả lập chưa được kiểm chứng bằng chạy thực tế.

Mã chuẩn bị được đặt ở worktree riêng; bản sao dự án đã bao gồm các thay đổi trước đó chưa commit. Môi trường Python và browser hiện nằm trong thư mục .venv của workspace gốc. Worktree này cũng nằm bên trong .venv gốc: **không xóa hoặc tái tạo .venv gốc** khi worktree còn ở đó. Chúng không tự chuyển theo worktree hoặc được cài cho người dùng khác.

## Khôi phục trên một máy hoặc worktree khác

Trong PowerShell tại thư mục worktree, tạo môi trường riêng và cài runtime, sau đó cài bộ test đã khóa:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install -r requirements-test.lock
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path (Get-Location) ".venv\playwright-browsers")
.\.venv\Scripts\python.exe -m playwright install chromium
```

Tải package và Chromium cần mạng; lưu ý browser phải đúng phiên bản Playwright. Trên worktree hiện tại chưa có .venv riêng, có thể dùng Python gốc nhưng cần chỉ rõ mã của worktree bằng PYTHONPATH:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) "src")
$env:PLAYWRIGHT_BROWSERS_PATH = "D:\project\slr-engine\.venv\playwright-browsers"
$python = "D:\project\slr-engine\.venv\Scripts\python.exe"
```

Hai biến chỉ đặt trong phiên PowerShell hiện tại; dùng lại trong mọi phiên chạy browser. Kiểm tra thông tin package bằng `& $python -m pip show pytest-playwright playwright pytest-cov`; kiểm tra folder browser bằng `Get-ChildItem $env:PLAYWRIGHT_BROWSERS_PATH`. Đây chỉ là kiểm tra hiện diện, không chứng minh ứng dụng chạy đúng. Nếu thay phiên bản, tái chốt lock test và cài browser tương thích.

Gỡ bỏ thử nghiệm bằng cách đóng tiến trình thử do chính mình khởi động và xóa *môi trường thử được tạo riêng* khi chắc chắn không chứa dữ liệu cần giữ. Không xóa .venv gốc, dữ liệu nghiên cứu hay cài đè lên môi trường thật để hoàn tác. Không commit khóa API, PDF riêng tư, trace hoặc log có dữ liệu thật.

## Cô lập và giả lập

- `isolated_data_dir` tạo thư mục tạm có dấu/khoảng trắng và marker, đặt SLR_ENGINE_DATA và SLR_OFFLINE_TEST=1; xóa khóa OpenAlex khỏi môi trường test. Helper GUI chỉ nhận thư mục có marker dưới thư mục tạm hệ thống; nếu pytest dùng basetemp ngoài đó, phải chủ động thay thiết kế cô lập.
- `fake_services` tạo server 127.0.0.1 trên cổng trống, gán SLR_OLLAMA_BASE_URL và SLR_OPENALEX_BASE_URL; server chỉ trả các response đã xếp hàng, không có route thì trả 404. Không lưu prompt, body, token hoặc query string trong danh sách request.
- Trong chế độ offline, cả hai endpoint phải được cấu hình đến 127.0.0.1 với cổng khác 11434; lấy PDF từ Internet bị chặn. Muốn giả lập phân trang có kiểm tra key, cung cấp chuỗi key **giả** trong test; không dùng key thật.
- Các luồng Semantic Scholar và Unpaywall cũng nhận endpoint giả qua `SLR_SEMANTIC_SCHOLAR_BASE_URL` và `SLR_UNPAYWALL_BASE_URL` khi `SLR_OFFLINE_TEST=1`. PDF giả chỉ được tải từ một trong các endpoint giả đã cấu hình trên 127.0.0.1, dùng cổng khác 11434. Bộ giả lập hiện có cần được mở rộng bằng response tương ứng trước khi dùng cho các luồng này.
- UI và worker do `start_test_app` tạo dùng cùng dữ liệu tạm và endpoint giả; worker và UI có log riêng, timeout khởi động 45 giây; cleanup chỉ kết thúc các process helper tạo. Helper thay mọi khóa thật bằng chuỗi giả để có thể mô phỏng phân trang, bỏ biến proxy và đặt NO_PROXY cho localhost. Mỗi ca phải chuẩn bị response trước khi UI/worker gọi.
- `SLR_TEST_PAUSE_AFTER_RESULT=1` chỉ có hiệu lực cùng `SLR_OFFLINE_TEST=1`. Worker tạo file `worker-result-paused` trong thư mục dữ liệu thử sau handler và trước cập nhật job; ca kiểm thử có thể kết thúc worker do chính nó tạo tại điểm này. Xóa marker chỉ trong dữ liệu thử để cho chạy tiếp. Điểm dừng này không đánh giá được độ bền transaction nếu handler chưa thực sự ghi kết quả.
- Những giới hạn trên là thiết kế chưa được xác nhận bằng test. Không coi chúng là bảo đảm hệ thống chặn toàn bộ mạng ở mức hệ điều hành; có thể áp dụng firewall cô lập cho lần chạy nếu cần bảo đảm mạnh hơn.

Đọc `tests/fixtures/slr/README.md` để biết dữ liệu và các đáp án còn thiếu. Scenario HTTP phải khớp định dạng từng handler; response mẫu không tự bảo đảm đi hết tám module. Không tự đưa kết quả AI giả vào báo cáo nghiên cứu.

## Lệnh dự kiến sau khi được yêu cầu chạy test

Các thư mục unit và integration cùng ca E2E chưa được viết; tạo chúng theo ma trận trước khi dùng:

```powershell
& $python -m pytest tests/unit tests/integration -v
& $python -m pytest tests/e2e -v --browser chromium --tracing retain-on-failure --screenshot only-on-failure
```

Test có marker live bị loại mặc định. Lần chạy live phải có chỉ dẫn rõ ràng, dữ liệu được phép dùng, key do chủ sở hữu cung cấp, giới hạn chi phí và cách lưu log an toàn; override marker mặc định bằng `-o addopts= -m live` khi thật sự được phép. Không đặt key trong file test hoặc screenshot.

Trace/screenshot và log có thể chứa dữ liệu nhạy cảm: giữ trong thư mục riêng của lần chạy, kiểm nội dung và xóa thông tin nhạy cảm trước khi chia sẻ. Playwright mặc định dùng `test-results/` và có thể dọn thư mục output trước mỗi lần chạy; nếu cần giữ lịch sử, chỉ định một thư mục output riêng cho từng lần. `artifacts/test-runs/`, `test-results/` và file coverage được gitignore; thư mục tạm do pytest tạo có chính sách dọn dẹp riêng của pytest. AppTest có thể giúp kiểm một widget, nhưng không thay test trình duyệt kèm worker.

## Bàn giao

Lần thực hiện sau: viết và chạy test offline → báo số đạt/thất bại/bị chặn → sửa lỗi và chạy lại → nghiệm thu giao diện và dữ liệu thật khi được yêu cầu → đo pilot và hiệu năng → rà hồ sơ → quyết định phát hành. Sau mỗi nhóm dừng để người dùng xem bằng chứng. `docs/acceptance/slr-mvp-template.md` là mẫu, không phải kết quả nghiệm thu.

GitHub Actions và plugin GitHub không bắt buộc cho máy cá nhân. Workflow hiện có chỉ đóng gói Windows; không thay đổi hay kích hoạt workflow, không tạo issue/release/deploy trong lượt này.
