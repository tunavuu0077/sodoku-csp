SUDOKU CSP WEB — INS3080
Yêu cầu: Python 3.10 trở lên, trình duyệt. Không cần pip.
1. Giải nén ZIP. Mở thư mục chứa app.py bằng VS Code.
2. Terminal > New Terminal. Chạy: python app.py (hoặc py app.py trên Windows).
3. Mở Chrome/Edge: http://127.0.0.1:8000
4. Nạp đề mẫu, chọn thuật toán, giải hoặc so sánh 3 phương pháp.
5. Dừng máy chủ bằng Ctrl+C trong Terminal.
Nếu cổng 8000 đang bận, đổi 8000 trong app.py thành 8001 và truy cập cổng mới.

Cấu trúc:
- sudoku_solver.py: giữ nguyên thuật toán Python của ứng dụng desktop.
- app.py: máy chủ HTTP, API POST /api/solve nhận bảng và phương pháp.
- static/index.html: cấu trúc giao diện.
- static/style.css: thiết kế giao diện.
- static/script.js: tương tác và kết nối API.

Chỉ chạy local; không phải triển khai Internet. Máy chủ tiêu chuẩn Python dùng cho demo, không dùng cho production. Sudoku 9x9, tìm lời giải đầu tiên, không kiểm tra tính duy nhất. Mỗi phép đo là một lần chạy; đề rất khó có thể mất nhiều thời gian. Để sửa đề đã giải, bấm Khôi phục đề gốc.
