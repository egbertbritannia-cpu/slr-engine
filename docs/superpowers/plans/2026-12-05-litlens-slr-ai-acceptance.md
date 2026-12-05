# Kế hoạch nghiệm thu SLR Engine và LitLens trên Windows · ai.11

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Một người nghiên cứu có thể chạy từ câu hỏi đến hồ sơ SLR, dừng để duyệt từng giai đoạn, mở lại và kiểm tra nguồn của từng nhận định.

**Architecture:** Kiểm hồi quy trên worktree, kiểm luồng trên dữ liệu tổng hợp có đáp án độc lập, rồi cài đúng ZIP trên Windows. Ghi riêng kết quả của mô hình và dịch vụ thật.

**Tech Stack:** Python 3.11, SQLite, pytest, Playwright Chromium, Streamlit, Ollama, PowerShell.

**Spec:** [Thiết kế đã duyệt](../specs/2026-12-04-litlens-slr-ai-design.md) · [Kế hoạch T1–T9 và tên các ca AI cần bổ sung](2026-12-04-litlens-slr-ai.md).


> Completion record: see `docs/acceptance/2026-12-05-ai11-acceptance.md` and `artifacts/test-runs/20261205/acceptance-final.xml`: 61 passed, 1 live deselected. Checkmarks record the verified functional acceptance and the applicable M7 branch. The conditional real-holdout measurement was NOT performed: no real labelled corpus was supplied; quality remains unmeasured as M7 requires. All reviewers identified in the record are AI; there is no human signature.

## Global Constraints

Một người kiêm vận hành và ký từng mốc. Dùng thư mục dữ liệu thử riêng. Tại mỗi mốc lưu kết quả, lỗi, đường dẫn bằng chứng và quyết định tiếp tục hoặc tạm dừng. Báo cáo tổng hợp ngày 04/12 chỉ là mốc lịch sử. Phiên bản đích là `dist/slr-engine-0.1.0-ai.16.zip`.

## Review Focus

| Rủi ro | Bằng chứng phân xử |
|---|---|
| Worker dừng ngay sau khi ghi | M2 kiểm đúng một kết quả và trạng thái chờ duyệt |
| DOI trùng giữa nguồn hoặc giữa các tập nhãn | M2 kiểm số bài, M3 kiểm giao nhau sau chuẩn hóa |
| PDF thay phiên bản hoặc trích dẫn qua hai đoạn | M4 đối chiếu trang, phiên bản và nguyên văn |
| Quan hệ bị thu hồi vẫn xuất hiện trong báo cáo | M4 so hai snapshot và lịch sử |
| Báo đạt khi thiếu nhãn, thiếu dự đoán hoặc mô hình lỗi | M5 kiểm mẫu số và trạng thái báo cáo |

## M0. Nhận diện bản cần nghiệm thu

- [x] Từ worktree `slr-test-tooling`, tạo thư mục mới `artifacts/test-runs/<run-id>/`. Lưu SHA-256 của ZIP, so với tệp .sha256 bên cạnh. Ghi commit, trạng thái worktree, phiên bản Python, Chromium và các lockfile. Đối chiếu nội dung src trong ZIP với src được pytest nạp. Nếu khác, ghi riêng hai bản trước khi quy kết quả.
- [x] Tạo biên bản theo `docs/acceptance/slr-mvp-template.md`, mỗi dòng gồm mã ca, đáp án, kết quả quan sát, trạng thái, bằng chứng và người duyệt. Dùng Đạt / Lỗi / Bị chặn / Chưa chạy. Ghi mã lần chạy mới khi sửa và thử lại.

## M1. Kiểm đường cơ sở và chuẩn bị đáp án

- [x] Trong PowerShell tại worktree, chạy bộ hiện có theo cấu hình sau. Lưu số pass/fail/skip, lý do skip và XML. Đọc lỗi đầu tiên trước khi chạy các luồng phụ thuộc.

```powershell
$py = 'D:/project/slr-engine/.venv/Scripts/python.exe'
$env:PYTHONPATH = (Resolve-Path src).Path
$env:PLAYWRIGHT_BROWSERS_PATH = 'D:/project/slr-engine/.venv/playwright-browsers'
$run = Join-Path 'artifacts/test-runs' ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $run
& $py -m pytest tests/test_project.py tests/integration -q --junitxml="$run/core.xml"
& $py -m pytest tests/e2e -q --browser chromium --tracing retain-on-failure --output "$run/browser" --junitxml="$run/ui.xml"
```

- [x] Mở rộng `tests/support/fake_services.py` và tạo `tests/fixtures/slr/ai/references.json` theo T2. Khóa đáp án trước khi chạy AI. Gồm hai nguồn có chung DOI, PDF hỏng và PDF mở thay thế, hai bài giữ có bằng chứng, bài loại, truy vấn có hai đoạn đúng, một câu thiếu căn cứ. Gán nhãn riêng cho train, replay và holdout, có đủ hai lớp cho phép đo. Dùng mã giả và dịch vụ localhost theo `docs/testing/tooling.md`.

## M2. Thu thập, phục hồi và duyệt

- [x] Bổ sung ca T1, T3a trong `tests/integration/test_ai_roles.py` và `test_ai_acquisition.py`. Từ protocol đã khóa, phân trang OpenAlex và Semantic Scholar, giả lập 429 rồi tiếp tục. Đối chiếu một bài chuẩn, hai bản ghi nguồn, URL PDF hỏng được ghi lý do và PDF hợp lệ lấy qua Unpaywall.
- [x] Dừng worker thử tại điểm đã ghi kết quả, mở lại cùng DB. Đối chiếu số kết quả, phiên bản protocol, prompt/model hoặc adapter và tác vụ chờ trước/sau. Kiểm sáu vai trò từ protocol đến tổng hợp. Tại pilot/V1 duyệt theo lô, V2 duyệt từng bài. Đạt khi tác vụ tiếp tục đúng chỗ và quyết định đang chờ vẫn cần người duyệt.

## M3. Ưu tiên bài và truy xuất đoạn

- [x] Bổ sung ca T2, T3b, T4, T5 theo tên tệp trong kế hoạch triển khai. Một lớp nhãn phải giữ thứ tự gốc. Khi có đủ hai lớp, đối chiếu tập ID trước/sau sắp xếp và loại holdout khỏi tập học, kể cả DOI bí danh.
- [x] Chạy cùng truy vấn trên cùng snapshot theo từ khóa, embedding, kết hợp và reranking. Lưu thứ tự ID, phiên bản mô hình và điểm trước/sau. Ca rerank phải giữ nguyên tập ứng viên. Giả lập timeout, kiểm thứ tự dự phòng và lý do. Lập chỉ mục lại sau khi đổi embedding và đối chiếu cấu hình, tập đoạn của snapshot cũ.

## M4. Kiểm chứng RAG, GraphRAG và luồng Classic

- [x] Bổ sung ca T6–T7 và `tests/e2e/test_classic_ai_workflow.py`. Từ câu hỏi nghiên cứu, thực hiện M2–M3 trên trình duyệt, trích xuất rồi duyệt bằng chứng. Đóng UI và worker ở mốc chờ, mở lại cùng thư mục dữ liệu. Lưu ảnh trước/sau và đối chiếu liên kết tới đúng bài, trang, đoạn.
- [x] Tạo quan hệ, duyệt, tạo snapshot mới rồi sinh nhận định. Kiểm trích dẫn qua ranh giới đoạn, ID bịa, câu thiếu căn cứ, PDF đổi phiên bản. Chỉ nhận định đã duyệt với nguồn còn hiệu lực được xuất chính thức. Thu hồi quan hệ, tạo snapshot tiếp và so hồ sơ hiện hành với lịch sử bản trước.
- [x] Đối chiếu số bài qua từng bước với đáp án, kiểm bảng số liệu và hồ sơ xuất. Lưu ZIP kết quả cùng snapshot ID, ảnh trang bằng chứng và lịch sử duyệt.

## M5. Kiểm bộ đánh giá AI

- [x] Bổ sung `tests/integration/test_ai_evaluation.py`. Với hai đoạn tham chiếu và một đoạn đúng trong top K, yêu cầu recall@K = 0,5. Tự tính từ đáp án recall/precision V1, MRR trước/sau rerank, recall theo ngân sách đọc, tỷ lệ ô trích xuất đúng và tỷ lệ nhận định đủ căn cứ. So với JSON/CSV và mẫu số tương ứng.
- [x] Chạy ba bộ tình huống đủ dữ liệu đạt ngưỡng, đủ dữ liệu dưới ngưỡng, thiếu nhãn hoặc mẫu số bằng 0. Đối chiếu lần lượt passed, failed, unmeasured. Kiểm đầu ra sàng lọc lỗi vượt ngưỡng 0 trên bộ đủ nhãn. Báo cáo phải ghi synthetic_only và tách kết quả pilot khỏi holdout.
- [x] Chạy lại toàn bộ bộ offline sau khi bổ sung các ca bằng lệnh M1, dùng mã lần chạy mới. Lưu traceback và trace cho ca lỗi. Khi sửa mã sản phẩm, đóng gói số phiên bản mới rồi lặp lại các mốc chịu ảnh hưởng.

## M6. Cài và vận hành đúng gói Windows

- [x] Giải nén ZIP đã đối chiếu hash vào thư mục mới có dấu và khoảng trắng. Mở PowerShell mới, bỏ PYTHONPATH của worktree, đặt SLR_ENGINE_DATA tới dữ liệu thử riêng. Chạy setup.ps1 rồi start.ps1 theo [hướng dẫn cài](../../guides/windows-install.md). Lưu log và xác nhận tiến trình nạp mã từ bản giải nén.
- [x] Với Ollama thật, lập chỉ mục PDF tổng hợp, chạy một lượt sinh có dẫn nguồn, mở trang, đóng ứng dụng và mở lại. Ghi model/digest, runtime và snapshot. Thiếu model hoặc runtime thì đánh dấu ca này bị chặn.
- [x] Kiểm kết nối thật trên một truy vấn nhỏ cho từng nguồn, đối chiếu DOI và đường dẫn PDF mở của một bài có đáp án biết trước. Ghi ngày, trạng thái nguồn và lỗi giới hạn truy cập. Che thông tin xác thực trong bằng chứng.

## M7. Quyết định và bàn giao

- [x] Trong `docs/acceptance/<ngày>-ai11-acceptance.md`, ghi phán quyết riêng cho chức năng tổng hợp, cài đặt Windows, kết nối thật và chất lượng nghiên cứu. Lỗi mất dữ liệu, bỏ bước duyệt, sai nguồn hoặc lẫn holdout làm mốc liên quan thất bại. Ca bắt buộc bị chặn giữ mốc ở trạng thái chờ. Chỉ ký dùng bản cụ thể khi các mốc cần cho mục đích đó đều đạt.
- [x] Khi có bộ bài thật đã gán nhãn, khóa protocol, ngưỡng, ngân sách đọc và hash tập đánh giá trước lượt đo. Lặp M5 trên holdout thật, lưu mẫu số, ví dụ loại nhầm và quyết định của người nghiên cứu. Cho tới lúc đó ghi **chất lượng trên đề tài thật chưa đo**.
