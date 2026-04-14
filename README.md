# low-vi-bot

`low-vi-bot` là fork tối giản từ `nanobot`, được thu hẹp để phục vụ đúng một mục tiêu: chạy bot Telegram bằng tiếng Việt với model nhỏ hỗ trợ tools, ưu tiên Ollama và đường OpenAI-compatible đơn giản.

Tên cũ `vi-nano-bot` vẫn được giữ như alias tương thích. Package Python nội bộ vẫn là `nanobot` để giảm churn khi tiếp tục tinh gọn và sinh data fine-tune.

Ở trạng thái hiện tại, hướng fine-tune và deploy thực tế đang bám hai base model `qwen2.5:0.5b` và `qwen3:0.6b`, với mục tiêu chạy được cả trên thiết bị yếu như Raspberry Pi 4 Model B 4GB.

Toàn bộ artifacts phục vụ train/eval/preset/runtime profile đã được tách khỏi source repo này sang một bundle độc lập đặt cạnh repo: `../vi-nano-bot.unsloth`.

## Phạm vi hiện tại
- Chỉ hỗ trợ kênh Telegram.
- Chỉ hỗ trợ provider `ollama` hoặc `custom` kiểu OpenAI-compatible.
- Chỉ giữ một bộ tool nhỏ: `list_dir`, `glob`, `grep`, `read_file`, `edit_file`, `write_file`, `exec`.
- Prompt, bootstrap và skills được Việt hóa, rút ngắn cho model nhỏ.
- Vẫn giữ các phần còn hữu dụng thực chiến: session file-based, streaming, media handling, voice transcription và kiểm tra URL nội bộ.
- Không còn Dream memory consolidation, web search, MCP, subagent, cron, heartbeat, API server, bridge WhatsApp hay các channel khác.

## Tại sao đổi tên thành `low-vi-bot`
Tên mới bám sát mục tiêu hơn:
- `low`: ưu tiên máy local yếu, model nhỏ, context ngắn và đường chạy ít nhiễu.
- `vi`: chỉ rõ phạm vi tiếng Việt ở giai đoạn hiện tại.
- `bot`: vẫn là một code bot dùng được thật, không phải bản demo stub.

## Cài đặt local

```bash
git clone <repo-cua-ban> low-vi-bot
cd low-vi-bot
pip install -e .
```

CLI chính sau khi cài là `low-vi-bot`. Alias tương thích `vi-nano-bot` vẫn còn.

## Khởi tạo nhanh

```bash
low-vi-bot init \
  --model ollama/qwen2.5:0.5b \
  --provider ollama \
  --allow-from "*"
```

Lệnh trên sẽ:
- với cài mới: tạo `~/.low-vi-bot/config.json` và `~/.low-vi-bot/workspace`
- với máy đã có `~/.vi-nano-bot`: tự dùng lại namespace cũ thay vì làm vỡ config/runtime đang chạy
- bật Telegram channel
- chèn placeholder `${TELEGRAM_BOT_TOKEN}` nếu bạn chưa truyền token trực tiếp

## Cấu hình mẫu

```json
{
  "agents": {
    "defaults": {
      "workspace": "~/.low-vi-bot/workspace",
      "model": "ollama/qwen2.5:0.5b",
      "provider": "ollama",
      "maxTokens": 192,
      "contextWindowTokens": 2048,
      "contextBlockLimit": 1024,
      "temperature": 0.0,
      "maxToolIterations": 4,
      "maxToolResultChars": 2800,
      "timezone": "Asia/Ho_Chi_Minh",
      "historyMaxMessages": 10
    }
  },
  "channels": {
    "sendProgress": false,
    "sendToolHints": false,
    "telegram": {
      "enabled": true,
      "token": "${TELEGRAM_BOT_TOKEN}",
      "allowFrom": ["*"],
      "groupPolicy": "mention",
      "streaming": false
    }
  },
  "providers": {
    "ollama": {
      "apiBase": "http://localhost:11434/v1"
    },
    "custom": {
      "apiKey": "",
      "apiBase": ""
    }
  },
  "tools": {
    "restrictToWorkspace": true,
    "exec": {
      "enable": true,
      "timeout": 25,
      "pathAppend": "",
      "allowedEnvKeys": []
    }
  }
}
```

Đây là sample nghiêng về runtime yếu như Pi 4 4GB. Nếu muốn dùng sẵn profile runtime và preset fine-tune, dùng bundle độc lập `../vi-nano-bot.unsloth`:
- `../vi-nano-bot.unsloth/runtime_configs/pi4_qwen2_5_0_5b.json`: lựa chọn an toàn hơn cho Pi 4.
- `../vi-nano-bot.unsloth/runtime_configs/pi4_qwen3_0_6b.json`: hiểu lệnh tốt hơn nhưng chậm hơn.
- `../vi-nano-bot.unsloth/datasets/unsloth_studio_qwen2_5_0_5b_rtx5070ti_16gb.yaml`
- `../vi-nano-bot.unsloth/datasets/unsloth_studio_qwen3_0_6b_rtx5070ti_16gb.yaml`

## Chạy với Ollama

1. Bật Ollama.

```bash
ollama serve
```

2. Kéo model.

```bash
ollama pull qwen2.5:0.5b
```

Nếu muốn thử model hiểu lệnh tốt hơn và chấp nhận chậm hơn trên Pi 4:

```bash
ollama pull qwen3:0.6b
```

3. Đặt token Telegram.

```bash
export TELEGRAM_BOT_TOKEN=<your-token>
```

4. Chạy bot.

```bash
low-vi-bot gateway
```

## Chạy trong Docker

### Lưu ý quan trọng
Nếu container cần gọi Ollama chạy trên máy host, `apiBase` trong config nên là:

```json
{
  "providers": {
    "ollama": {
      "apiBase": "http://host.docker.internal:11434/v1"
    }
  }
}
```

### Build và chạy

```bash
docker compose build
docker compose up -d
```

Compose sẽ mount cả namespace mới lẫn namespace cũ để container tự nhận đúng runtime data:
- host mới: `~/.low-vi-bot`
- host cũ: `~/.vi-nano-bot`
- container: `/home/lvb/.low-vi-bot` và `/home/lvb/.vi-nano-bot`

## Chat trực tiếp để test

Gửi một message duy nhất:

```bash
low-vi-bot chat -m "Phan tich cau truc repo hien tai"
```

Chạy chế độ interactive:

```bash
low-vi-bot chat
```

## Bộ skills hiện có
- `tool-discipline`: ép quy trình dùng tool ngắn gọn, ổn định.
- `code-workflow`: quy trình xử lý yêu cầu sửa mã nguồn.

Cả hai skill đều ngắn, viết tiếng Việt và được nạp mặc định.

## Bundle data và eval
Source repo này không còn chứa bộ train/eval bên trong nữa. Các artifacts đó đã được tách sang bundle độc lập `../vi-nano-bot.unsloth`, gồm:
- `../vi-nano-bot.unsloth/datasets/train_messages.jsonl` và `../vi-nano-bot.unsloth/datasets/val_messages.jsonl`: bộ train/val chính.
- `../vi-nano-bot.unsloth/datasets/train_alpaca.jsonl` và `../vi-nano-bot.unsloth/datasets/val_alpaca.jsonl`: format dự phòng.
- `../vi-nano-bot.unsloth/eval/holdout_cases.json`: holdout nhỏ để kiểm tra lại hành vi sau fine-tune.
- `../vi-nano-bot.unsloth/datasets/dataset_manifest.json`: manifest mô tả counts, target models và focus của dataset.
- Data hiện ưu tiên nhận diện `vi-nano-bot`, correction follow-up kiểu “sửa lại thành...”, tool-use thực tế và thói quen trả lời ngắn cho Pi 4 4GB.

## Những gì đã cố tình bỏ
Các phần dưới đây được xem là không phù hợp với mục tiêu fine-tune model nhỏ ở giai đoạn này, nên đã bị loại khỏi đường chạy chính:
- Dream / memory consolidation tự động.
- Skill creator và hệ sinh thái skill động.
- Web search, web fetch, MCP, subagent.
- Heartbeat, cron, API server.
- Các channel ngoài Telegram.
- WhatsApp bridge và các phụ thuộc Node.js.

## Ghi chú cho bước fine-tuning sau
Fork này được chuẩn bị để ở phiên làm việc tiếp theo có thể tạo dữ liệu huấn luyện sát runtime thật hơn. Những điểm đã được cố định để dễ tạo data:
- Ngôn ngữ mặc định là tiếng Việt.
- Tool set rất nhỏ và ổn định.
- Prompt nền ngắn hơn rõ rệt.
- Bỏ bớt các capability mà model nhỏ khó học ổn định.
- Skill không tự sinh, chỉ có skill cấp sẵn.
- Xem thêm `FINE_TUNE_SOURCE_MAP.md` để đọc nhanh toàn bộ kiến trúc còn lại.

## Giới hạn hiện tại
- Chưa có cơ chế tự quản lý memory phức tạp như bản gốc.
- Mới có holdout eval gọn, chưa có harness benchmark đầy đủ để chấm tự động mọi case.
- Repo hiện có 4 smoke test tối thiểu cho config, command surface, facade và skills loader.
- Trong phiên hiện tại mới xác nhận được bước sinh dataset qua WSL; chưa chạy `pytest` hay Docker thật end-to-end cho toàn repo.
