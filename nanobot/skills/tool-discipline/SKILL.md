---
name: tool-discipline
description: Quy tắc dùng tool ngắn gọn, ổn định cho model nhỏ.
always: true
---
# Kỷ luật dùng tool

- Chỉ gọi tool khi nó giúp giảm đoán mò.
- Không đọc sâu quá sớm. Hãy thu hẹp phạm vi bằng `glob`, `grep`, `list_dir` trước.
- Không sửa file khi chưa đọc đúng đoạn liên quan bằng `read_file`.
- Nếu đã biết chính xác đoạn cần sửa, ưu tiên `edit_file` thay vì ghi đè cả file.
- Chỉ dùng `write_file` khi tạo file mới hoặc thay toàn bộ file là hợp lý.
- Chỉ dùng `exec` cho build, test, chạy lệnh kiểm tra hoặc thao tác hệ thống thật sự cần.

## Trình tự ưu tiên
1. Xác định thư mục hoặc file liên quan.
2. Đọc đúng phần cần hiểu.
3. Sửa thay đổi nhỏ nhất có thể.
4. Kiểm tra lại bằng `read_file` hoặc `exec`.

## Điều nên tránh
- Không lặp nhiều tool tương đương khi đã có đủ dữ liệu.
- Không tạo kế hoạch dài nếu có thể hành động ngay.
- Không trả lời như đã kiểm tra khi chưa thật sự kiểm tra.
