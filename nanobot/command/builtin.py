"""Lenh built-in toi gian cho low-vi-bot."""

from __future__ import annotations

import asyncio
import os
import sys

from nanobot import __version__
from nanobot.bus.events import OutboundMessage
from nanobot.command.router import CommandContext, CommandRouter
from nanobot.utils.helpers import build_status_content
from nanobot.utils.restart import set_restart_notice_to_env


async def cmd_stop(ctx: CommandContext) -> OutboundMessage:
    """Dung cac task dang chay trong session hien tai."""

    loop = ctx.loop
    tasks = loop._active_tasks.pop(ctx.key, [])
    cancelled = 0
    for task in tasks:
        if task.done():
            continue
        if task.cancel():
            cancelled += 1
    for task in tasks:
        try:
            await task
        except (asyncio.CancelledError, Exception):
            pass

    content = "Da dung cong viec hien tai." if cancelled else "Khong co cong viec nao dang chay."
    return OutboundMessage(
        channel=ctx.msg.channel,
        chat_id=ctx.msg.chat_id,
        content=content,
        metadata=dict(ctx.msg.metadata or {}),
    )


async def cmd_status(ctx: CommandContext) -> OutboundMessage:
    """Tra ve thong tin runtime cho session hien tai."""

    loop = ctx.loop
    session = ctx.session or loop.sessions.get_or_create(ctx.key)
    history = session.get_history(max_messages=0)
    context_tokens_estimate = loop._last_usage.get("prompt_tokens", 0)
    if context_tokens_estimate <= 0:
        context_tokens_estimate = min(len(history) * 120, loop.context_window_tokens)

    return OutboundMessage(
        channel=ctx.msg.channel,
        chat_id=ctx.msg.chat_id,
        content=build_status_content(
            version=__version__,
            model=loop.model,
            start_time=loop._start_time,
            last_usage=loop._last_usage,
            context_window_tokens=loop.context_window_tokens,
            session_msg_count=len(history),
            context_tokens_estimate=context_tokens_estimate,
        ),
        metadata={**dict(ctx.msg.metadata or {}), "render_as": "text"},
    )


async def cmd_restart(ctx: CommandContext) -> OutboundMessage:
    """Khoi dong lai process hien tai."""

    msg = ctx.msg
    set_restart_notice_to_env(channel=msg.channel, chat_id=msg.chat_id)

    async def _do_restart() -> None:
        await asyncio.sleep(1)
        os.execv(sys.executable, [sys.executable, "-m", "nanobot", *sys.argv[1:]])

    asyncio.create_task(_do_restart())
    return OutboundMessage(
        channel=msg.channel,
        chat_id=msg.chat_id,
        content="Dang khoi dong lai...",
        metadata=dict(msg.metadata or {}),
    )


async def cmd_new(ctx: CommandContext) -> OutboundMessage:
    """Xoa hoi thoai hien tai va bat dau lai tu dau."""

    loop = ctx.loop
    session = ctx.session or loop.sessions.get_or_create(ctx.key)
    session.clear()
    loop.sessions.save(session)
    loop.sessions.invalidate(session.key)
    return OutboundMessage(
        channel=ctx.msg.channel,
        chat_id=ctx.msg.chat_id,
        content="Da tao hoi thoai moi.",
        metadata=dict(ctx.msg.metadata or {}),
    )


async def cmd_help(ctx: CommandContext) -> OutboundMessage:
    """Tra ve danh sach lenh."""

    return OutboundMessage(
        channel=ctx.msg.channel,
        chat_id=ctx.msg.chat_id,
        content=build_help_text(),
        metadata={**dict(ctx.msg.metadata or {}), "render_as": "text"},
    )


def build_help_text() -> str:
    """Noi dung tro giup ngan gon cho Telegram."""

    return "\n".join(
        [
            "Lenh san co:",
            "/new - Tao hoi thoai moi",
            "/stop - Dung cong viec dang chay",
            "/restart - Khoi dong lai bot",
            "/status - Xem thong tin runtime",
            "/help - Xem danh sach lenh",
            "",
            "Bot uu tien tra loi bang tieng Viet va su dung tool tren workspace.",
        ]
    )


def register_builtin_commands(router: CommandRouter) -> None:
    """Dang ky bo lenh mac dinh."""

    router.priority("/stop", cmd_stop)
    router.priority("/restart", cmd_restart)
    router.exact("/new", cmd_new)
    router.exact("/status", cmd_status)
    router.exact("/help", cmd_help)
