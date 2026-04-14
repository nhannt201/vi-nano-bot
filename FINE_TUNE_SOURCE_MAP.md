# FINE_TUNE_SOURCE_MAP

## Muc tieu file nay
- Day la ban do doc nhanh cho phien sinh data fine-tune sau.
- Uu tien giup agent moi vao repo hieu ngay: bot nay con gi, bo gi, luong chay o dau, nen doc file nao truoc.
- Thu muc repo hien tai co the van ten `vi-nano-bot`, nhung ten user-facing da doi thanh `low-vi-bot`.
- Package Python noi bo van la `nanobot`.

## Dinh danh hien tai
- Ten chinh: `low-vi-bot`.
- Alias cu van giu: `vi-nano-bot`.
- Namespace moi cho cai dat moi: `~/.low-vi-bot`.
- Namespace cu van duoc tu dong nhan lai neu da ton tai: `~/.vi-nano-bot`.

## Bot nay con lam duoc gi
- Telegram long polling, streaming text va media co ban.
- Nhan prompt tieng Viet, giu tool loop gon cho model nho.
- Goi model qua OpenAI-compatible path cho `ollama` hoac `custom`.
- Doc/ghi workspace, grep, glob, chay lenh shell co gioi han.
- Luu session file-based de truy vet hoi thoai va tool turns.
- Co voice transcription va URL safety checks nen van dung duoc thuc te, khong chi la bot demo.

## Cac phan da bo co chu dich
- Dream / memory consolidation tu dong.
- Web search, web fetch, MCP, subagent.
- Heartbeat, cron, API server.
- Tat ca channel ngoai Telegram.
- WhatsApp bridge va phu thuoc Node.js.
- Skill creation dong boi model.

## Luong chay chinh
1. CLI vao tu `nanobot/cli/commands.py`.
2. Telegram nhan tin o `nanobot/channels/telegram.py`.
3. Message vao `nanobot/bus/queue.py`.
4. Xu ly vong lap o `nanobot/agent/loop.py`.
5. Prompt duoc lap o `nanobot/agent/context.py` tu templates + memory + skills.
6. Session lich su luu o `nanobot/session/manager.py`.
7. Model call di qua `nanobot/providers/openai_compat_provider.py`.
8. Tools dang ky trong `nanobot/agent/tools/`.

## Nhung file nen doc truoc
- `nanobot/cli/commands.py`: entrypoints `init`, `gateway`, `chat`, `show-config`.
- `nanobot/channels/telegram.py`: command `/start`, `/help`, inbound/outbound, streaming, media.
- `nanobot/agent/loop.py`: tool loop, retry, progress, session orchestration.
- `nanobot/agent/context.py`: system prompt + bootstrap + skill loading.
- `nanobot/session/manager.py`: dang luu session JSONL, rat quan trong cho data extraction.
- `nanobot/providers/openai_compat_provider.py`: provider duy nhat thuc te con giu.
- `nanobot/config/schema.py`: gia tri mac dinh co y nghia cho model nho.
- `nanobot/templates/agent/identity.md`: persona ngan gon theo tieng Viet.
- `nanobot/templates/TOOLS.md`: tool surface chinh xac.
- `nanobot/skills/tool-discipline/SKILL.md` va `nanobot/skills/code-workflow/SKILL.md`: ky luat prompt cap san.

## Runtime data quan trong cho sinh data
- Session JSONL: `<workspace>/sessions/*.jsonl`.
- Memory scaffold: `<workspace>/memory/MEMORY.md`.
- Lich su tom tat: `<workspace>/memory/history.jsonl`.
- Oversized tool outputs: `<workspace>/.nanobot/tool-results/...`.
- Media tam va file Telegram: runtime `media/` duoi namespace dang dung.

## Dang du lieu session
- Moi file session la JSONL.
- Dong dau tien la metadata, co `_type = metadata`.
- Cac dong sau la message voi `role`, `content`, timestamp va co the co `tool_calls`, `tool_call_id`, `name`, `reasoning_content`.
- `Session.get_history()` co logic canh gioi de tranh bat dau giua mot tool turn. Khi sinh data tu raw session, nen ton trong logic nay.

## Nang luc can giu khi sinh data
- Van cho phep model lap ke hoach ngan roi dung tool, khong chi tra loi suong.
- Uu tien turn ngan, tieng Viet, it nhieu cap prompt de model nho hoc on dinh hon.
- Telegram response style ngan hon CLI.
- Khong nen sinh data cho feature da bi bo, vi se lam nhieu runtime hien tai.

## Goi y chia tap data
- Loai 1: hoi dap ngan, khong dung tool.
- Loai 2: tim file -> doc file -> tom tat.
- Loai 3: grep/glob -> sua file -> kiem tra lai.
- Loai 4: tool discipline, biet ngung dung tool khi da du du lieu.
- Loai 5: Telegram brevity, tra loi ngan gon va de quet.

## Nhung diem de trich xuat supervision tot
- Thu tu tool call thuc te trong session.
- Cach prompt nen duoc Viet hoa va rut gon.
- Built-in command surface rat nho: `/new`, `/stop`, `/status`, `/help`.
- Welcome/help/status text cung la nguon data phong cach canh gioi kha tot.

## Validation state hien tai
- Da cleanup cay ma va check loi tinh trong workspace.
- Da co 4 smoke test toi thieu cho config defaults, builtin commands, facade, skills loader.
- Chua chay `pytest` va Docker that trong phien nay vi may hien tai thieu Python runtime usable va Docker CLI.

## Neu phien sau can doc rat nhanh
- Bat dau tu file nay.
- Sau do doc `README.md`.
- Roi doc 5 file theo thu tu: `nanobot/cli/commands.py`, `nanobot/channels/telegram.py`, `nanobot/agent/loop.py`, `nanobot/agent/context.py`, `nanobot/session/manager.py`.
- Neu muc tieu la sinh data tool-use, tap trung vao `session/manager.py`, `agent/loop.py`, `templates/TOOLS.md`, va hai built-in skills.