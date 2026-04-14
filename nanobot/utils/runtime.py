"""Runtime helpers cho low-vi-bot."""

from __future__ import annotations

from typing import Any

from nanobot.utils.helpers import stringify_text_blocks

EMPTY_FINAL_RESPONSE_MESSAGE = (
    "Toi da chay xong tool nhung chua tao duoc cau tra loi cuoi cung. "
    "Hay thu lai voi yeu cau gon hon hoac ro hon."
)

FINALIZATION_RETRY_PROMPT = "Hay dua ra cau tra loi cuoi cung cho nguoi dung dua tren ngu canh phia tren."

LENGTH_RECOVERY_PROMPT = (
    "Ban vua cham gioi han output. Hay tiep tuc dung ngay cho dang, "
    "khong nhac lai, khong xin loi, khong tom tat lai."
)


def empty_tool_result_message(tool_name: str) -> str:
    return f"({tool_name} da chay xong nhung khong co ket qua hien thi)"


def ensure_nonempty_tool_result(tool_name: str, content: Any) -> Any:
    if content is None:
        return empty_tool_result_message(tool_name)
    if isinstance(content, str) and not content.strip():
        return empty_tool_result_message(tool_name)
    if isinstance(content, list):
        if not content:
            return empty_tool_result_message(tool_name)
        text_payload = stringify_text_blocks(content)
        if text_payload is not None and not text_payload.strip():
            return empty_tool_result_message(tool_name)
    return content


def is_blank_text(content: str | None) -> bool:
    return content is None or not content.strip()


def build_finalization_retry_message() -> dict[str, str]:
    return {"role": "user", "content": FINALIZATION_RETRY_PROMPT}


def build_length_recovery_message() -> dict[str, str]:
    return {"role": "user", "content": LENGTH_RECOVERY_PROMPT}


def external_lookup_signature(tool_name: str, arguments: dict[str, Any]) -> str | None:
    return None


def repeated_external_lookup_error(
    tool_name: str,
    arguments: dict[str, Any],
    seen_counts: dict[str, int],
) -> str | None:
    return None
