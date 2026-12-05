"""The fourteen official screens; help describes real application behavior."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ScreenSpec:
    code: str
    title: str
    pattern: str
    help_text: str


_rows = [
    ("Dự án nghiên cứu", "teal", "Chọn Dự án → Tạo dự án… trên thanh menu để bắt đầu. Dữ liệu được lưu trên máy."),
    ("Tổng quan", "teal", "Số liệu và kiểm định theo protocol đang chọn. Xác nhận cần được xem lại khi đầu vào thay đổi."),
    ("Protocol", "lavender", "Thiết lập, duyệt hoặc tạo bản sửa protocol. Hãy lưu nội dung trước khi chuyển dự án hoặc protocol."),
    ("Tìm và nhập bài", "teal", "Theo dõi nguồn tìm kiếm, phân biệt thăm dò và chính thức; kiểm tra provenance trước khi dùng dữ liệu."),
    ("Sàng lọc V1", "lavender", "Chốt tập đầu vào và nhãn tham chiếu trước pilot. Kết quả AI cần người dùng kiểm tra và duyệt."),
    ("Toàn văn V2", "teal", "Đối chiếu PDF và trang trích dẫn trước khi quyết định. PDF thay đổi có thể làm quyết định cũ không còn hiện hành."),
    ("Snowballing", "teal", "Truy vết trích dẫn từ bài đủ điều kiện. Bài mới vẫn cần đi qua sàng lọc V1 và toàn văn V2."),
    ("Bằng chứng", "lavender", "Bằng chứng phải gắn với toàn văn và vị trí nguồn. Đề xuất trích xuất chỉ được dùng sau khi kiểm tra."),
    ("Kiểm chéo", "lavender", "Phiếu kiểm chéo V1 giữ tính mù. Phân xử được lưu trong lịch sử, không âm thầm ghi đè dữ liệu gốc."),
    ("Đóng góp nhóm", "teal", "Trao đổi gói JSON cục bộ. Nhập gói không tự động chấp nhận các quyết định và bằng chứng."),
    ("Tổng hợp", "lavender", "Tạo snapshot có bằng chứng trước AI tổng hợp. Kiểm tra bằng chứng, phản chứng và phạm vi trước khi duyệt."),
    ("Kiểm định", "sand", "Xác nhận của người dùng không bỏ qua readiness và các cổng chất lượng khi xuất hồ sơ."),
    ("Tác vụ", "lavender", "Hàng đợi thuộc dự án hiện tại. Chỉ tiếp tục hoặc chạy lại khi trạng thái tác vụ cho phép."),
    ("Xuất hồ sơ", "sand", "Tạo snapshot bất biến rồi kiểm tra readiness. Hồ sơ chính thức chỉ xuất được khi đáp ứng các cổng chất lượng."),
]
SCREENS = {title: ScreenSpec(f"{i:02}", title, pattern, help_text) for i, (title, pattern, help_text) in enumerate(_rows)}


def get_screen(stage: str | None) -> ScreenSpec:
    try:
        return SCREENS[stage if stage is not None else "Dự án nghiên cứu"]
    except KeyError as exc:
        raise ValueError("Unknown screen") from exc
