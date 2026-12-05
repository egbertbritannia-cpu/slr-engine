# Cấu trúc SLR Engine

Trạng thái: cấu trúc hiện hành, đã di chuyển và kiểm chứng import cùng kiểm thử unit/tích hợp.

| Vị trí | Trách nhiệm |
| --- | --- |
| src/slr_engine/core/ | Kho dữ liệu, schema, hàng đợi, cấu hình, backup và dịch vụ Ollama |
| src/slr_engine/workflows/protocol.py | Khai báo, duyệt và sửa protocol |
| src/slr_engine/workflows/search/ | Nguồn tìm, truy vấn, nhập bài, khử trùng và snowball |
| src/slr_engine/workflows/screening/ | Sàng lọc V1/V2, pilot và kiểm chéo |
| src/slr_engine/workflows/extraction/ | PDF, bằng chứng và trích xuất |
| src/slr_engine/workflows/synthesis/ | Nhận định, tổng hợp và rubric |
| src/slr_engine/workflows/review/ | Kiểm định giai đoạn, ghi chú và gộp đóng góp |
| src/slr_engine/workflows/reporting/ | Snapshot, điều kiện chất lượng, PRISMA và xuất hồ sơ |
| src/slr_engine/ai/ | Retrieval, reranking, RAG, graph và active learning |
| src/slr_engine/ai/agents/ | Theo dõi agent và phản biện |
| src/slr_engine/ai/evaluation/ | Tập đánh giá và đo kết quả AI/truy xuất |
| src/slr_engine/ui/ | Giao diện Streamlit và Classic Mac |
| tests/unit/, integration/, e2e/ | Kiểm tra đơn vị, tích hợp và trình duyệt |
| tests/fixtures/, support/ | Dữ liệu tổng hợp và hạ tầng kiểm thử |
| scripts/ | Chỉ setup.ps1, start.ps1 và package.ps1 |
| docs/ | Kiến trúc, hướng dẫn, thiết kế, kế hoạch và hồ sơ nghiệm thu |
| references/coursework/ | Nguồn yêu cầu Week 6/7 |

Đặt quy tắc riêng của một giai đoạn SLR trong workflows, kể cả khi giai đoạn đó gọi LLM. Đặt công cụ AI có thể được gọi độc lập trong ai. Dùng hạ tầng chung từ core; không sao chép cùng một hàm vào nhiều nhóm. __init__.py không import hàng loạt module.

core.worker là điểm điều phối được phép import handler nghiệp vụ/AI. Lệnh python -m slr_engine.core.worker và đường Streamlit src/slr_engine/ui/app.py được giữ. Đường import Python workflow cũ được thay; không có lớp chuyển tiếp cho API Python cũ.

skills và các submodule giữ tại gốc. .venv cùng worktree/browser hiện có giữ nguyên. Dữ liệu nghiên cứu ở USERPROFILE/SLR-Engine hoặc SLR_ENGINE_DATA, không nằm trong mã nguồn. artifacts/test-runs chứa bằng chứng; dist chứa gói; tmp chứa dữ liệu thử/khôi phục. Cả ba bị Git ignore và không được đóng kèm bản cài. Không xóa chúng như cache khi chưa xác định nội dung.

Tài liệu kế hoạch/thiết kế chi tiết và chỉ mục docs/README.md chỉ có trong repo. Hướng dẫn dùng được đóng kèm: [Windows](../guides/windows-install.md). Nguồn gốc: [kiến trúc](SLR_Multi_Agent_Architecture.md), [Week 6](../../references/coursework/week6_full.html), [Week 7](../../references/coursework/week7_full.html).
