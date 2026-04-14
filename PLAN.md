# Kế hoạch chuyển đổi low-vi-bot

## Mục tiêu giai đoạn 1
- Tách từ `nanobot` sang một project mới tối giản.
- Chỉ giữ Telegram và OpenAI-compatible/Ollama.
- Việt hóa prompt, bootstrap và skills.
- Giảm số tool để hợp với model nhỏ.
- Đóng gói Docker cho chạy thử nghiệm.

## Đã làm trong giai đoạn này
- Viết lại `config`, `provider registry`, `AgentLoop`, `CLI`, `ChannelManager`.
- Bỏ Dream, cron, heartbeat, web, MCP, subagent khỏi đường chạy chính.
- Giữ lại bộ tool: `list_dir`, `glob`, `grep`, `read_file`, `edit_file`, `write_file`, `exec`.
- Tạo skill `tool-discipline` và `code-workflow` bằng tiếng Việt.
- Đổi tên user-facing từ `vi-nano-bot` sang `low-vi-bot`.
- Chuyển cài mới sang namespace `~/.low-vi-bot`, nhưng vẫn tự nhận `~/.vi-nano-bot` nếu máy đã có runtime cũ.
- Tạo Dockerfile và docker-compose tối giản.
- Xóa vật lý channel/provider/test/docs/bridge legacy không còn thuộc scope mới.
- Thay bộ test cũ bằng bộ test tối giản đúng scope Telegram + Ollama/custom.
- Xác nhận không còn lỗi tĩnh trong workspace sau khi rút gọn cây mã.
- Tạo `FINE_TUNE_SOURCE_MAP.md` để phiên sau sinh data fine-tune đọc nhanh kiến trúc còn lại.

## Những thứ chủ động skip ở giai đoạn này
- Tự tạo skill mới bằng model.
- Kênh ngoài Telegram.
- Memory consolidation kiểu Dream.
- API server tương thích OpenAI.
- Bridge Node.js và các channel phụ thuộc ngoài Python.

## TODO cho giai đoạn 2
1. Chuẩn hóa log/session để dễ trích xuất data fine-tuning.
2. Tạo script sinh dữ liệu huấn luyện từ session/tool traces.
3. Thêm vài case eval nhỏ cho model Qwen nhỏ dùng tool.
4. Rà soát lại wording tiếng Việt ở các lỗi nội bộ nếu muốn làm dữ liệu sạch hơn.
5. Chạy test/runtime thật trên máy có Python và Docker đầy đủ.

## Rủi ro còn lại
- Chưa chạy `pytest` hay container thật trong phiên này vì môi trường Windows hiện tại không có Python interpreter và Docker.
- Một số message lỗi từ tool/provider vẫn mang hơi hướng tiếng Anh nội bộ.
- Chưa benchmark chính thức với model fine-tuned thực tế.
