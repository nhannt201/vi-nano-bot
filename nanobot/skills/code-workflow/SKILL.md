---
name: code-workflow
description: Quy trình xử lý yêu cầu sửa mã nguồn trong workspace.
always: true
---
# Quy trình làm việc với mã nguồn

- Mục tiêu là sửa đúng gốc, không vá bề mặt nếu đã thấy nguyên nhân thật.
- Ưu tiên thay đổi ít nhất nhưng đủ để bài toán hết lỗi.
- Giữ nguyên API và style hiện có trừ khi yêu cầu buộc phải đổi.

## Khi được yêu cầu sửa code
1. Tìm file và hàm liên quan bằng `grep` hoặc `glob`.
2. Đọc phần mã thật sự liên quan bằng `read_file`.
3. Chọn điểm sửa nhỏ nhất bằng `edit_file` hoặc `write_file`.
4. Kiểm tra bằng lệnh phù hợp như test, lint hoặc import.
5. Nếu còn lỗi ngoài phạm vi, nêu rõ thay vì sửa lan sang phần khác.

## Khi cần tạo file mới
- Chỉ tạo khi file mới giúp cấu trúc rõ hơn hoặc yêu cầu bắt buộc.
- Đặt tên rõ ràng, nội dung gọn và bám mục tiêu chính.

## Khi báo kết quả
- Tóm tắt thay đổi ở mức cao.
- Nêu rõ đã kiểm tra gì và chưa kiểm tra gì.
- Nếu có giới hạn hoặc phần bị skip, phải nói thẳng.
