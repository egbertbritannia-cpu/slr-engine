# Dữ liệu giả lập SLR

Tất cả tên bài, DOI, nhãn và số liệu ở đây là dữ liệu tự tạo; không sử dụng tài liệu nghiên cứu hoặc PDF của người dùng. Các DOI chỉ là chuỗi minh họa, không truy xuất trên mạng.

- records.csv, records.ris: dữ liệu từ hai nguồn; snowball.bib: một bản ghi đến từ tìm theo trích dẫn.
- ID giả là nhãn đối chiếu của bộ mẫu, không phải UUID paper do ứng dụng tạo; khi xây kịch bản phải ghi ánh xạ từ record_id nguồn sang UUID paper sau nhập. BibTeX có record_id riêng vì parser không giữ citation key.
- expected.json: điều biết trước do con người định nghĩa độc lập với code xuất; tổng PRISMA ứng với kịch bản phân xử được ghi rõ, không gồm hai gói đóng góp. Kiểm P1 với tập 11 và 12 bài riêng, không suy từ bộ bảy nguồn này.
- source.pdf: PDF ba trang tự tạo (trang 1 có số liệu; trang 2 trống; trang 3 có phản chứng); corrupt.pdf: bytes có header PDF nhưng không phân tích được.
- reviewer-example.csv: chỉ minh họa bất đồng; phải thay placeholder bằng ID packet/paper thật được tạo trong môi trường test. Người giả lập không chứng minh việc kiểm chéo độc lập của một nghiên cứu thật.
- http/scenarios.json: mẫu payload. Mỗi ca gọi fake_services.enqueue(method, path, spec...); gói payload bình thường trong {"json": payload}, còn các ca lỗi đã có status/json/raw.
- timeout là độ trễ 31 giây cho OpenAlex; timeout_ollama_generate là 301 giây để vượt timeout 300 giây hiện có. Cân nhắc monkeypatch ở test cùng tiến trình để tránh chờ lâu; worker riêng cần đo hoặc rút timeout có kiểm soát trước khi dùng.
- contribution-a.json và contribution-b.json cùng DOI, có bất đồng V1 và bằng chứng; thay protocol_hash bằng hash của protocol thử trước khi nhập. Đây là mẫu tổng hợp chưa chạy qua ứng dụng, không mặc định coi là gói hợp lệ.

Nguồn W7: P1 >= 12 bài; P2 >= 90% cột Tool/LLM có dữ liệu; P3 >= 50% cột kết quả có con số; P4 >= 50% cột hạn chế có dữ liệu; P5 metric có tên cụ thể. Đối chiếu chi tiết với week7_full_content.md trước khi khóa đáp án cho từng case.
