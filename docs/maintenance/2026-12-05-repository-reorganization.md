# Biên bản tổ chức lại thư mục SLR Engine

Ngày: 05/12/2026, giờ Việt Nam. Thực hiện trực tiếp trên main theo thiết kế và kế hoạch đã được người dùng duyệt. Mốc bắt đầu: 39e7005; không push hoặc deploy dịch vụ bên ngoài.

## Vị trí hiện hành

| Nhóm | Vị trí |
| --- | --- |
| Hạ tầng và worker | src/slr_engine/core/ |
| Các bước SLR | src/slr_engine/workflows/ |
| Công cụ AI dùng chung | src/slr_engine/ai/ |
| Giao diện Classic | src/slr_engine/ui/ |
| Test đơn vị | tests/unit/core/ |
| Test tích hợp AI | tests/integration/ai/ |
| Test tích hợp core | tests/integration/core/ |
| Test liên giai đoạn | tests/integration/test_acceptance_core.py |
| Test trình duyệt, fixture và hạ tầng | tests/e2e/, tests/fixtures/, tests/support/ |
| Kiến trúc | docs/architecture/ |
| Hướng dẫn vận hành | docs/guides/ |
| Nguồn môn học | references/coursework/ |

Các nhóm workflows: protocol, search, screening, extraction, synthesis, review và reporting. ai chứa retrieval, reranking, RAG, evidence_graph, active_learning, agents và evaluation. Bảng module và nguyên tắc đặt mã nằm trong [hướng dẫn cấu trúc](../architecture/repository-structure.md).

31 module trước đây trong workflow/ được di chuyển nguyên vẹn và cập nhật import. API import Python slr_engine.workflow cũ không còn được hỗ trợ; không giữ lớp chuyển tiếp. Chữ ký hàm, thuật toán, prompt/hash, job kind/key/payload, schema và snapshot được bảo toàn. So sánh toàn bộ AST của 50 module hiện hữu sau quy đổi tên import xác nhận chỉ đổi đường import; các package marker mới chỉ chứa docstring.

Đường chạy vẫn là python -m slr_engine.core.worker và Streamlit src/slr_engine/ui/app.py. core.worker vẫn là điểm điều phối được phép import handler nghiệp vụ/AI. Không phát sinh migration schema hoặc phụ thuộc mới. Xem [hướng dẫn Windows](../guides/windows-install.md).

## Tài liệu, dữ liệu và tệp được bảo vệ

- Kiến trúc ban đầu chuyển từ gốc tới docs/architecture/SLR_Multi_Agent_Architecture.md; ba nguồn Week 6/7 chuyển vào references/coursework/. Hash cả bốn nguồn được giữ nguyên.
- Hướng dẫn Windows đầy đủ chuyển tới docs/guides/windows-install.md. docs/windows-install.md chỉ còn liên kết chuyển hướng để bảo toàn đường dẫn được tệp riêng docs/screen-spec.md sử dụng; không có hai bản hướng dẫn độc lập.
- Chỉ mục docs/README.md, thiết kế và kế hoạch chi tiết chỉ có trong repo. Hồ sơ nghiệm thu cũ giữ số liệu, checksum và đường dẫn mô tả môi trường tại thời điểm chạy; chỉ các liên kết điều hướng được cập nhật.
- 219 tệp riêng chưa được theo dõi ở mốc bắt đầu được đối chiếu hash và giữ nguyên, gồm docs/screen-spec.md và các skill cá nhân. Không thay đổi submodule skill.
- Giữ nguyên .venv, worktree slr-test-tooling, browser và cache công cụ. Không đổi ACL của .pytest_cache đang bị Windows từ chối quyền truy cập.
- Dữ liệu nghiên cứu vẫn ở USERPROFILE/SLR-Engine hoặc SLR_ENGINE_DATA. Không sửa DB/PDF của người dùng; các kiểm tra chỉ dùng dữ liệu tổng hợp dưới thư mục tạm có marker.
- artifacts/test-runs, dist và tmp tiếp tục là dữ liệu cục bộ bị Git ignore; không dọn hoặc chuyển các hồ sơ cũ trong đợt này.

## Kiểm chứng

- Baseline collection: 61 ca offline, 1 ca live bị loại. Collection sau di chuyển giữ nguyên cả 61 ca, thêm đúng 1 kiểm tra tương thích ai.17, không trùng hoặc mất ca.
- Trước di chuyển: 2 passed trong 27,22 giây cho tương thích kho cũ và khôi phục worker. ZIP fixture tổng hợp được tạo bởi mã trước di chuyển, khóa SHA256 trong expected.json và không tạo lại bằng mã mới.
- Sau di chuyển: 53 passed, 1 live bị loại, 1 cảnh báo pytest trong 110,90 giây cho toàn bộ unit và integration. Test worker thật đọc job pending, snapshot và schema từ fixture ai.17, khởi động lại không thêm paper/search_page trùng.
- Kiểm tài liệu: 41 liên kết cục bộ hợp lệ ở mốc sắp xếp tài liệu, không có link thiếu; nguồn tham khảo và tệp riêng giữ nguyên hash.
- Lượt hồi quy toàn bộ: **61 passed, 1 error, 1 live bị loại**, 932,28 giây. Một ca tạo dự án dừng ở setup vì health check HTTP trả BadStatusLine trước khi có assertion nghiệp vụ; mã và assertion không bị sửa để xử lý kết quả này. Kiểm lại riêng đúng ca đó: **1 passed**, 141,71 giây. Như vậy cả 62 ca offline đã có kết quả đạt qua hai lượt; không gọi đây là một lượt tổng xanh 62/62. Báo cáo gốc full.xml/full.log và startup-recheck.xml/startup-recheck.log được giữ riêng.
- Wheel cài ngoài repo: 33 module tải từ đúng thư mục installed, CSS Classic hiện diện và cả 61 tệp Python/CSS khớp từng byte với mã nguồn. Không dùng editable source để chứng minh bản cài.
- Kiểm ZIP và khởi động giao diện/worker của wheel lẫn ZIP dùng dữ liệu tổng hợp có dấu, dịch vụ localhost và PID do chính lượt thử tạo. Kết quả bàn giao cuối, đường import và dữ liệu thử được ghi riêng tại package-check.json; chỉ bàn giao khi kiểm gói và smoke đều đạt.

Bằng chứng của lượt này nằm trong artifacts/test-runs/20261205-structure-c53f55524324441c83e096d248ee6db8/: baseline.json, module-map.json, test-map.json, migration-check.json, collection-check.json, compatibility-before.xml, core-after.xml, full.xml, wheel-check.json và package-check.json. Log/trace nằm cạnh từng báo cáo. Các công cụ nghiệm thu dùng một lần được giữ trong thư mục bằng chứng, không trở thành script vận hành.

Ca live gọi model/dịch vụ thật không nằm trong đợt này. Việc đổi cấu trúc không phải là một lần nghiệm thu lại chất lượng khoa học hoặc đo độ chính xác AI trên tập nhãn độc lập.

## Khôi phục và bàn giao

Mỗi giai đoạn được lưu commit riêng. Dùng mốc 39e7005 và bảng ánh xạ trong bằng chứng để đối chiếu hoặc đảo riêng thay đổi cần phục hồi; không dùng git clean/reset --hard làm mất tệp riêng. Dữ liệu không đổi schema nên không có bước phục hồi dữ liệu thật từ fixture thử.

Gói mới dùng nhãn ai.18 nếu còn trống, không ghi đè ai.17. CRC, SHA256, danh sách tệp, byte mã/CSS và import từ bản cài/giải nén được đối chiếu với repo. Mã băm và commit bàn giao cuối nằm trong package-check.json và handoff.json cục bộ để tránh sửa lại gói sau khi tạo.
