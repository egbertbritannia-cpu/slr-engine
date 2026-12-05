# Rà soát độc lập tích hợp prototype

Phạm vi: `d9c01c4..e43bb88`, nhánh `feat/official-prototype`. Reviewer độc lập gpt-6.2-astra, chỉ đọc, không sửa checkout hoặc gọi agent khác. Suite tại thời điểm review: 84 passed, 1 live deselected. Không có mục “Declined to judge”. Hoàn thiện sửa lỗi vào 06/12/2026, Asia/Saigon.

## Các phát hiện cần sửa

1. Form graph có hai nút submit, mặc định Enter gửi nút đầu tiên: có thể ghi quyết định khác ý định khi đang sửa quan hệ. Cần tắt Enter submit hoặc tách form và kiểm tra lịch sử đã lưu.
2. Click dự án đang được chọn làm xóa lựa chọn protocol cũ và có thể reset form chưa lưu. Cần tiêu thụ event như no-op khi ID dự án không đổi; kiểm tra hai revision và nội dung chưa lưu.
3. Giải thích graph từ model và lý do sàng lọc đang dùng Markdown qua `st.write`; dữ liệu cần hiển thị nguyên văn, không tải ảnh/diễn giải link từ model. Cần dùng plain text và kiểm tra dữ liệu Markdown chứa URL ảnh.

## Góp ý nhỏ được ghi nhận

Đọc mọi protocol đầy đủ của mọi dự án trên mỗi rerun làm chi phí tăng theo các dự án không hoạt động. Tối ưu truy vấn metadata là cải tiến hiệu năng tiếp theo; chưa thay đổi chiến lược tải dữ liệu trong lượt sửa lỗi này.

## Kiểm tra bổ sung

Chuẩn bị bản tải xuống thật rồi chuyển giữa hai protocol đã duyệt trong cùng dự án; xác minh nút tải cũ biến mất. Reviewer đánh giá “With fixes”; không phát hiện Critical. Kết quả sửa và bộ kiểm thử sau sửa được ghi trong biên bản nghiệm thu chính.

## Kết quả sửa theo kiểm thử

- Enter trong ô sửa quan hệ: kiểm thử tái hiện thêm một review ngoài ý muốn (3 thay vì 2); đặt `enter_to_submit=False`, xác minh Enter không ghi DB và nút sửa vẫn lưu đúng người duyệt. Ba quyết định graph hiển thị bằng radio trực tiếp trong form.
- Chọn lại dự án: kiểm thử tái hiện revision `a2` bị đổi thành `a1`; event nay được tiêu thụ nhưng giữ nguyên context, kiểm tra cả nội dung form chưa lưu trong trình duyệt.
- Dữ liệu nguyên văn: kiểm thử tái hiện Markdown bị định dạng và ảnh tham chiếu; dùng `st.text` cho lý do, giải thích graph, claim/citation RAG, abstract và metadata liên quan. Các URL ảnh thử nghiệm được chặn ngay trong test; sau sửa không phát sinh request. Font plain text vẫn là FindersKeepers SLR.
- Kiểm tra download cùng dự án: đã chuẩn bị ZIP theo protocol một, chuyển protocol hai và tạo snapshot mới; nút tải bản cũ không xuất hiện.
- Bộ kiểm tra tập trung sau sửa: **19 passed**, 2 cảnh báo của môi trường test, 36,89 giây. Suite đầy đủ sau sửa được ghi riêng trong biên bản nghiệm thu chính. Không gọi thêm reviewer theo quy trình một lượt review và một lượt sửa có TDD.
