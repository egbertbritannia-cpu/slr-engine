# Classic Macintosh SLR Interface Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Chuyển toàn bộ giao diện SLR Engine sang phong cách Classic Macintosh với các cửa sổ cố định, giữ nguyên quy trình nghiên cứu và chức năng hiện có.

**Architecture:** Giữ Streamlit, worker Python và SQLite. Tạo một lớp giao diện tái sử dụng cho theme, khung và một số điều khiển tương tác theo mẫu Figma; dùng widget Streamlit hiện có khi đáp ứng yêu cầu. Mỗi nhóm màn hình được chuyển lần lượt và kiểm tra hồi quy trước khi tiếp tục.

**Tech Stack:** Python >= 3.11, Streamlit 1.68.0 hiện có, Streamlit Components v2 khi thực sự cần, HTML/CSS/JavaScript của component, pytest, pytest-playwright, Chromium; Windows localhost.

**Spec:** `docs/superpowers/specs/2026-12-04-classic-mac-slr-interface-design.md` (người dùng duyệt 04/12/2026); đối chiếu `docs/superpowers/specs/2026-12-04-slr-engine-mvp-design.md` và `docs/acceptance/2026-12-04-synthetic-acceptance-report.md`.

## Global Constraints

- Thực hiện trong worktree `D:\project\slr-engine\.venv\worktrees\slr-test-tooling`, nhánh `slr-test-tooling`, gồm các thay đổi MVP chưa commit; không ghi đè nhánh chính hay xóa .venv gốc chứa worktree.
- Người dùng chọn phong cách Macintosh cổ điển sát mẫu, cửa sổ cố định và Streamlit cùng component tùy chỉnh. Không thêm cửa sổ kéo/chồng, tài khoản nhóm hay backend mới.
- Áp dụng đủ 13 mục: Tổng quan, Protocol, Tìm và nhập bài, Sàng lọc V1, Toàn văn V2, Snowballing, Bằng chứng, Kiểm chéo, Đóng góp nhóm, Tổng hợp, Kiểm định, Tác vụ, Xuất hồ sơ. Giữ nghiệp vụ, dữ liệu và các cổng chất lượng hiện hành.
- Trước khi viết code giao diện, Task 0 phải có node Figma, ảnh render chi tiết, thông số và quyền dùng asset/font. Phiên lập kế hoạch hiện chưa có công cụ Figma để đọc node; không tự suy đoán màu, font hoặc tọa độ từ ảnh tổng quan. Nếu chưa lấy được chi tiết thì dừng phần phụ thuộc và nêu chính xác điều cần để mở lại truy cập.
- Giữ nguyên khả năng duyệt V1 theo lô, V2 từng bài, pilot, provenance, điểm kiểm định, tạm dừng/tiếp tục, xuất nháp/chính thức và phân biệt quyết định AI/người dùng/người kiểm chéo.
- Chỉ dùng dữ liệu giả và service giả cho test tự động; không chạy inference thật, gửi dữ liệu nghiên cứu hay gọi OpenAlex thật trong quá trình triển khai UI.
- Không đưa nội dung paper, PDF, đường dẫn người dùng hoặc output model vào HTML/JS có thể thực thi. Chuyển dữ liệu qua API component và render bằng `textContent`/thuộc tính an toàn; không dùng `innerHTML` cho dữ liệu động.
- Hỗ trợ tiếng Việt, phím Tab/Enter/Space, focus nhìn thấy, nhãn và trạng thái bằng chữ, nội dung dài và cuộn. Ưu tiên font pixel của mẫu khi đủ glyph và có quyền dùng; nếu không, ghi nguồn font thay thế.
- Không sửa file Figma, tạo việc trên GitHub, phát hành hoặc deploy trong kế hoạch này. Thay đổi code, công cụ và test chỉ thực hiện khi người dùng yêu cầu triển khai kế hoạch.

## Review Focus

1. Tên dự án/paper có HTML, dấu tiếng Việt, emoji hoặc rất dài: giữ nguyên dưới dạng chữ, không thực thi, không tràn khung — Task 1, 2, 6.
2. Nhấp liên tục, Streamlit rerun hoặc refresh khi lưu: không nhân đôi quyết định/job và không mất dữ liệu đã lưu — Task 3, 4, 5.
3. Thiếu abstract/PDF, PDF hỏng, lỗi nguồn hoặc model: trạng thái và hành động bị khóa phản ánh dữ liệu thật, có đường xử lý — Task 3, 4.
4. Protocol/V1/PDF thay đổi, reviewer bất đồng, người dùng quay lại sau gián đoạn: cảnh báo cần rà lại, duy trì lịch sử và chặn xuất chính thức khi thiếu điều kiện — Task 4, 5.
5. Màn hình nhỏ, 200% zoom, font pixel thiếu dấu hoặc điều hướng bằng bàn phím: nội dung đọc được, các thao tác có tên và focus, không ẩn nội dung bắt buộc — Task 1, 6.

---

## Hiện trạng và đầu vào cho người thực hiện

- Giao diện hiện tại nằm trong `src/slr_engine/ui/app.py` và `src/slr_engine/ui/panels.py`; danh sách 13 mục là `st.sidebar.radio`, dự án/protocol là `st.sidebar.selectbox`, có CSS toàn cục nhỏ. Không giả định code backend cần thay đổi.
- Đã có fixture và ca thử trong `tests/conftest.py`, `tests/e2e/conftest.py`, `tests/e2e/test_acceptance_ui.py`, `tests/integration/test_acceptance_core.py`, `tests/integration/test_recovery.py` và `tests/support/`. Ca E2E hiện có dùng sidebar test ID; khi đổi navigation phải cập nhật locator theo vai trò/nhãn, không xóa ca nghiệp vụ.
- 24/24 ca tổng hợp từng đạt; đó là baseline ở thời điểm trước thiết kế mới, không chứng minh UI mới đạt. Windows có lỗi đường dẫn quá dài chưa giải quyết và các giới hạn dữ liệu thật còn mở trong báo cáo.
- `requirements.lock` khóa runtime; `requirements-test.lock` khóa tooling. Giữ hai lock nếu không cần thay dependency; nếu cần thay, cập nhật cùng chỉ dẫn cài Windows và xác nhận tương thích.
- Tham khảo chính thức: [Streamlit theming](https://docs.streamlit.io/develop/concepts/configuration/theming), [Components v2](https://docs.streamlit.io/develop/concepts/custom-components/overview), [đăng ký component](https://docs.streamlit.io/develop/concepts/custom-components/components-v2/register), [pytest-playwright](https://playwright.dev/python/docs/intro).

## Cấu trúc file dự kiến

| File | Trách nhiệm |
|---|---|
| `docs/design/classic-mac-reference.md` | Node/ảnh Figma, thông số, giấy phép, font, cách đối chiếu; không sao chép bí mật hoặc link asset tạm. |
| `.streamlit/config.toml` | Theme Streamlit ổn định, các giá trị được đối chiếu từ Figma. |
| `src/slr_engine/ui/mac/theme.py`, `src/slr_engine/ui/mac/styles.css` | Nạp theme/tokens và CSS do dự án sở hữu, không đưa nội dung nghiên cứu vào CSS. |
| `src/slr_engine/ui/mac/shell.py` | Vỏ app, tên dự án, điều hướng, khung cố định và trạng thái; không chứa nghiệp vụ. |
| `src/slr_engine/ui/mac/components.py`, `src/slr_engine/ui/mac/frontend/` | Thành phần v2 có tương tác cần thiết, dữ liệu vào/ra rõ ràng; chỉ tạo component sau khi xác định khoảng thiếu của widget native. |
| `src/slr_engine/ui/app.py`, `src/slr_engine/ui/panels.py` | Nối khung và component tới tất cả chức năng hiện có; tách file lớn chỉ khi có ranh giới rõ, không đổi tên hàm công khai đang dùng nếu không cần. |
| `src/slr_engine/ui/mac/assets/` | Chỉ chứa asset/font từ nguồn được phép, phiên bản và giấy phép rõ; assets phải được đóng gói để chạy offline. |
| `tests/e2e/test_mac_shell.py`, `tests/e2e/test_mac_workflows.py` | Kiểm điều hướng, trạng thái, hành trình và truy cập; kế thừa fixture giả lập sẵn có. |
| `docs/testing/mac-ui-acceptance.md` | Bảng node Figma → màn hình, ảnh so sánh, các kết quả kiểm và giới hạn. |

Các file trên là dự kiến, chưa được tạo trong lượt viết kế hoạch.

## Thiết lập lệnh cho các task thực thi

Chạy từ thư mục worktree. Dùng Python ở .venv gốc và tạm ở đường dẫn ngắn để tránh lỗi Windows đã thấy. Mỗi lần chạy tạo thư mục mới; không xóa dữ liệu hay cache của người dùng:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
$env:PLAYWRIGHT_BROWSERS_PATH = 'D:\project\slr-engine\.venv\playwright-browsers'
$taskTemp = 'D:\project\slr-engine\.venv\t\' + [guid]::NewGuid().ToString('N').Substring(0,8)
New-Item -ItemType Directory -Path $taskTemp -Force | Out-Null
$env:TEMP = $taskTemp
$env:TMP = $taskTemp
$python = 'D:\project\slr-engine\.venv\Scripts\python.exe'
$macRun = Join-Path (Get-Location) ('artifacts\test-runs\mac-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $macRun | Out-Null
```

Với test browser, chỉ định `--output` tới thư mục mới cho mỗi lần chạy, để trace/screenshot cũ không bị ghi đè. Trước khi chạy lại cùng một lệnh, tạo giá trị `$macRun` mới như trên. Lần thử trước cho thấy download Chromium trong sandbox có thể bị hủy dù server trả 200; nếu tái hiện, ghi rõ và chỉ chạy ngoài sandbox khi được hệ thống cho phép. Giữ lại log, trace và XML của từng lần, không đánh dấu một task đạt khi chưa chạy test của task đó.

## Task 0: Chốt tham chiếu Figma và baseline

**Files:** Create `docs/design/classic-mac-reference.md`; read `docs/acceptance/2026-12-04-synthetic-acceptance-report.md` and Figma file.
**Interfaces:** Produces bảng `node ID → ảnh render → thành phần/màn hình → thông số → asset/font → nguồn/quyền → cách kiểm`; Task 1–6 dùng bảng này.

- [ ] Kiểm tra công cụ Figma được kết nối trong phiên thực thi. Trước khi gọi `get_design_context`, đọc skill `figma:figma-design-to-code`, tạo session nếu công cụ hỗ trợ và yêu cầu screenshot trong lần gọi đầu. Đọc đúng node Windows, Controls, Menus, Icons, Fonts, Patterns và màn hình ví dụ; lấy ảnh render chi tiết và design context có độ trung thực cao cho node dùng để triển khai. Nếu response quá thưa, đọc thêm node con; không thay thế bằng ảnh tổng quan.
- [ ] Ghi tên file, node ID, kích thước, màu, viền, typography, trạng thái component, asset và license sau khi đọc; lưu ảnh tham chiếu hoặc mã nhận diện theo cách được phép. Kiểm font hiển thị `Tiếng Việt: Đề tài, Bằng chứng, đã duyệt`; xác nhận quyền font và asset trước khi phân phối. Đánh dấu chưa rõ là chặn, không bịa thông số.
- [ ] Chọn node làm chuẩn cho khung, navigation, nút, input, bảng, hộp trạng thái và trạng thái focus/disabled; ghi rõ thành phần nào cần component v2 và thành phần nào giữ native. Tạo danh sách những điểm bộ kit không định nghĩa để người triển khai quyết định phù hợp.
- [ ] Chạy baseline hiện có bằng `& $python -m pytest tests -v --browser chromium --tracing retain-on-failure --screenshot only-on-failure --output "$macRun/baseline-browser" --junitxml="$macRun/baseline.xml"`; so sánh với báo cáo cũ, ghi tất cả lỗi thay vì mặc định baseline vẫn đạt.

**Điều kiện qua cửa:** Có tham chiếu đủ chi tiết và quyền sử dụng; baseline được ghi nhận. Chưa có Figma context hoặc license thì không khởi động Task 1–6 phụ thuộc.

## Task 1: Theme, font và khung cửa sổ cố định

**Files:** Create `.streamlit/config.toml`, `src/slr_engine/ui/mac/__init__.py`, `theme.py`, `styles.css`, `shell.py`; create/copy assets được phép vào `src/slr_engine/ui/mac/assets/`; modify `src/slr_engine/ui/app.py`; create `tests/e2e/test_mac_shell.py`.

**Interfaces:** `load_mac_theme() -> None` nạp CSS tĩnh do dự án sở hữu; `mac_panel(title: str, *, key: str) -> DeltaGenerator` tạo vùng native có tiêu đề cố định, các widget đặt trong container Streamlit; `render_mac_header(project_title: str | None) -> None` hiển thị dữ liệu an toàn. Không giả định component v2 có thể bọc widget Streamlit bên trong HTML của nó.

- [ ] Viết `test_shell_matches_reference_and_preserves_text`: tạo dự án giả tên `Nghiên cứu <script>alert(1)</script> Đặng`; assert tên hiện nguyên văn, không có dialog JS, khung/heading hiện và không mất nội dung. Chạy test mới, xác nhận thất bại vì chưa có khung Macintosh.
- [ ] Từ bảng Task 0, thêm token màu/độ dày viền/font/spacing theo node, theme config và bộ khung với API Streamlit hỗ trợ. Không dùng selector dựa vào class hash hay cấu trúc DOM Streamlit không cam kết; nếu theme không thể đạt chi tiết nào, ghi thành limitation thay vì giả vờ giống.
- [ ] Thiết lập font và assets được phép, kèm giấy phép và package data; kiểm khi cài từ gói Windows chứ không chỉ chạy source. Ký tự thiếu glyph phải dùng fallback tiếng Việt; không thay nguyên đoạn bằng ảnh.
- [ ] Chạy `& $python -m pytest tests/e2e/test_mac_shell.py::test_shell_matches_reference_and_preserves_text -v --browser chromium --output "$macRun/shell-browser"`; kỳ vọng PASS. Chụp ở 1366×768 và đối chiếu node có cùng tỷ lệ; ghi những sai khác còn lại.

## Task 2: Điều hướng và trạng thái thật

**Files:** Modify `src/slr_engine/ui/mac/shell.py`, `components.py`, `frontend/`, `src/slr_engine/ui/app.py`; modify `tests/e2e/test_acceptance_ui.py`; add `tests/e2e/test_mac_shell.py`.

**Interfaces:** `render_navigation(stages: list[str], selected: str, *, key: str) -> str` nhận đúng tên các mục hiện có, trả một mục hợp lệ; component không trực tiếp gọi backend. `render_status(label: str, value: str, *, key: str) -> None` chỉ nhận nội dung hiển thị từ Python.

- [ ] Viết `test_all_13_stages_keyboard_navigation_and_active_state`: Tab/Enter/Space chọn từng mục, xác nhận mục active và heading tương ứng; reload giữ hoặc khôi phục trạng thái theo cách hiện hữu, không mất project/protocol. Kỳ vọng lỗi trước khi nav mới tồn tại.
- [ ] Tái sử dụng danh sách 13 mục và mapping hiện có; nếu widget native không đạt node Figma, xây component v2 có role/tên, active và focus, gửi lựa chọn qua callback/state. Gắn khóa ổn định; không thực thi HTML do người dùng nhập.
- [ ] Nối số lượng và trạng thái vào dữ liệu có thật từ `project_overview`, `latest_reviews` và `list_project_jobs` khi chúng sẵn có; khi chưa chọn protocol hiển thị trạng thái phù hợp. Không chạy model/API để dựng navigation.
- [ ] Cập nhật test UI hiện hữu dùng `get_by_role`/`get_by_label` của điều hướng mới; giữ kiểm tra đầy đủ 13 mục và không có exception. Chạy `& $python -m pytest tests/e2e/test_mac_shell.py tests/e2e/test_acceptance_ui.py::test_navigation_shows_each_stage_without_application_exception -v --browser chromium --output "$macRun/nav-browser"`; kỳ vọng PASS.

## Task 3: Tổng quan, protocol và tìm/nhập bài

**Files:** Modify `src/slr_engine/ui/app.py` và `src/slr_engine/ui/mac/`; create `tests/e2e/test_mac_workflows.py`.

**Interfaces:** Dùng `mac_panel` và navigation từ Task 1–2; giữ nguyên lệnh gọi `save_draft`, `approve_protocol`, `amend_protocol`, `import_records`, `start_openalex_search` và chức năng xử lý lỗi/gộp trùng.

- [ ] Viết `test_protocol_and_import_survive_rerun`: tạo protocol hợp lệ trong UI, duyệt, nhập CSV giả; chuyển màn hình/reload, đối chiếu project, protocol, số nguồn và bản ghi trong SQLite. Thêm case thiếu trường bắt buộc vẫn không được duyệt.
- [ ] Chuyển mục Tổng quan, Protocol và Tìm và nhập bài sang khung/menu theo Figma, giữ toàn bộ nhãn/đầu vào, lựa chọn profile, sửa phiên bản, nhập CSV/RIS/BibTeX và quyết định nguồn trùng. Trạng thái lỗi và source chưa hoàn tất phải có chữ.
- [ ] Kiểm dùng Tab, tên dài và text chứa `<script>` trong tên/RQ/metadata: chỉ hiển thị như văn bản, không mở dialog, không làm vỡ layout. Không chuyển đổi text thành HTML bằng interpolation.
- [ ] Chạy `& $python -m pytest tests/e2e/test_mac_workflows.py::test_protocol_and_import_survive_rerun tests/integration/test_acceptance_core.py::test_import_formats_dedup_and_conflict -v --browser chromium --output "$macRun/protocol-browser"`; kỳ vọng PASS.

## Task 4: V1, V2, snowball và bằng chứng

**Files:** Modify `src/slr_engine/ui/app.py`, `src/slr_engine/ui/panels.py`, `src/slr_engine/ui/mac/`; modify `tests/e2e/test_mac_workflows.py`.

**Interfaces:** Giữ `screening_form(db, project_id, revision, paper_id, stage)`, `document_form`, `v2_panel`, `automation_panel`, `snowball_panel`, `evidence_form` và `bulk_extraction_panel`; component mới nhận sự kiện, còn quyết định và lưu dữ liệu tiếp tục qua hàm nghiệp vụ hiện có.

- [ ] Viết `test_screening_pdf_and_evidence_keep_provenance`: pilot chỉ mở lượt lớn sau duyệt; V1 Unsure thiếu abstract; V2 yêu cầu PDF/trang/đoạn thật; nhập PDF giả, duyệt V2, lưu bằng chứng, reload và đối chiếu DB. Click lặp không được tạo thêm quyết định vì rerun; nếu chức năng hiện tại cho phép người dùng cố ý sửa quyết định, lịch sử sửa có lý do vẫn được giữ.
- [ ] Chuyển phần V1/V2 và thanh xử lý sang khung cổ điển; thể hiện AI/nhãn duyệt tách biệt, nhãn lý do và dấu hiệu thiếu dữ liệu, đang chạy, lỗi, tạm dừng. Không đổi cách chốt pilot hay duyệt theo lô.
- [ ] Chuyển Snowballing và Evidence; giữ seed, hướng, truy vết nguồn, bảng/paper/trang, critic và hàng chờ. Cửa sổ PDF/nội dung dài có cuộn và không che nút duyệt.
- [ ] Chạy `& $python -m pytest tests/e2e/test_mac_workflows.py::test_screening_pdf_and_evidence_keep_provenance tests/e2e/test_acceptance_ui.py::test_review_pdf_evidence_and_draft_download tests/integration/test_acceptance_core.py -v --browser chromium --output "$macRun/screening-browser"`; kỳ vọng PASS. Đối chiếu ảnh V1/V2 với node Controls và Windows tương ứng.

## Task 5: Kiểm chéo, tổng hợp, kiểm định, tác vụ và xuất

**Files:** Modify `src/slr_engine/ui/app.py`, `src/slr_engine/ui/panels.py`, `src/slr_engine/ui/mac/`; modify `tests/e2e/test_mac_workflows.py`.

**Interfaces:** Dùng các hàm hiện có `crosscheck_panel`, `contribution_panel`, `synthesis_panel`, `record_review`, `resume_job`, `create_snapshot`, `export_snapshot`; không thay đổi sơ đồ dữ liệu hay điều kiện `readiness`.

- [ ] Viết `test_checkpoint_resume_and_draft_export`: tạo checkpoint, thay đầu vào để sinh trạng thái cần rà lại; tạo job giả, pause/resume, refresh; xuất ZIP nháp, đối chiếu evidence/PRISMA và chặn chính thức nếu gate chưa đạt.
- [ ] Chuyển các mục Kiểm chéo, Đóng góp nhóm, Tổng hợp, Kiểm định, Tác vụ và Xuất hồ sơ; thể hiện lịch sử, bất đồng, reviewer, lý do, các gate P1–P5 và điều kiện còn thiếu bằng nội dung thật. Không trình bày người tự kiểm là reviewer độc lập.
- [ ] Xác nhận các lần click/refresh không tự duyệt hoặc tạo trùng job/snapshot ngoài hành vi đã thiết kế; hiển thị failure và nút chạy lại phù hợp. Đối chiếu hai lần xuất cùng snapshot về số đếm, record và liên kết evidence.
- [ ] Chạy `& $python -m pytest tests/e2e/test_mac_workflows.py::test_checkpoint_resume_and_draft_export tests/integration/test_recovery.py tests/integration/test_acceptance_core.py -v --browser chromium --output "$macRun/export-browser"`; kỳ vọng PASS.

## Task 6: Khả dụng, tính đúng và nghiệm thu tổng hợp

**Files:** Modify `tests/e2e/test_mac_shell.py`, `tests/e2e/test_mac_workflows.py`, `docs/testing/mac-ui-acceptance.md`, `docs/windows-install.md`; chỉ cập nhật `docs/superpowers/plans/2026-12-04-slr-engine-progress.md` bằng kết quả thực tế.

**Interfaces:** Báo cáo ghi phiên bản code, model giả, môi trường, từng node Figma, ảnh thực tế, kết quả test, lỗi và các sai khác. Trạng thái mỗi mục là đạt/không đạt/bị chặn/chưa chạy.

- [ ] Viết `test_accessibility_and_small_viewport`: viewport 1366×768 và 1024×768, zoom 200%, tên/abstract dài và chữ Việt, Tab/Enter/Space; xác nhận nhãn, focus nhìn thấy, không cắt nút hoặc văn bản bắt buộc, và trạng thái không phụ thuộc riêng màu.
- [ ] Kiểm kê mọi asset/font dùng trong code, đường dẫn đóng gói, license và tỷ lệ hiển thị; ảnh đối chiếu cho Tổng quan, Protocol, V1, V2, Evidence và Xuất. Mỗi mục còn lại có tối thiểu ảnh hoặc ghi nhận chức năng. Không dùng screenshot nguyên trang Figma làm asset giao diện.
- [ ] Chạy bộ hồi quy toàn bộ: `& $python -m pytest tests -v --browser chromium --tracing retain-on-failure --screenshot only-on-failure --output "$macRun/final-browser" --junitxml="$macRun/final.xml"`; đọc output, xử lý lỗi phát sinh do thay đổi và chạy lại ca liên quan.
- [ ] Trên ứng dụng chạy từ gói Windows hoặc môi trường tái tạo, kiểm font/assets offline, mở và đóng lại, backup/restore một dự án giả. Ghi rõ nếu chưa thể tạo gói và đừng coi chạy từ source là cài máy đích.
- [ ] Ghi ma trận đủ 13 mục, hành trình và ảnh, kết quả test cùng các giới hạn cũ/mới. Kết luận riêng “giao diện tổng hợp đạt” và “MVP nghiên cứu đạt”; không đóng điều kiện dữ liệu thật, đường dẫn dài hoặc reviewer độc lập nếu chưa có bằng chứng.

## Kiểm tra kế hoạch trước khi giao

- Task 0 là điều kiện bắt buộc vì tham chiếu Figma chi tiết hiện chưa truy cập được; kế hoạch không cam kết mã màu hay font chưa được xác minh.
- Task 1–2 chịu trách nhiệm vỏ chung; Task 3–5 bao phủ đủ 13 mục, Task 6 kiểm thử và báo cáo. Hành trình được bổ sung vào bộ test có sẵn, không thay thế test nghiệp vụ.
- Component v2 không được coi là wrapper chứa native widgets; event và dữ liệu động phải đi qua API hỗ trợ và callback an toàn.
- Không commit các thay đổi chưa được phân loại từ trước; người triển khai cần kiểm tra diff và lưu bằng chứng. Các thao tác GitHub/release/deploy không thuộc phạm vi.
