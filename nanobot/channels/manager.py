"""Quan ly channel toi gian: chi khoi tao Telegram va route outbound."""

from __future__ import annotations

import asyncio

from loguru import logger

from nanobot.bus.events import OutboundMessage
from nanobot.bus.queue import MessageBus
from nanobot.channels.base import BaseChannel
from nanobot.channels.telegram import TelegramChannel
from nanobot.config.schema import Config
from nanobot.utils.restart import consume_restart_notice_from_env, format_restart_completed_message


class ChannelManager:
    """Khoi tao channel Telegram va gui outbound den dung dich."""

    def __init__(self, config: Config, bus: MessageBus):
        self.config = config
        self.bus = bus
        self.channels: dict[str, BaseChannel] = {}
        self._dispatch_task: asyncio.Task | None = None
        self._init_channels()

    def _init_channels(self) -> None:
        telegram_cfg = self.config.channels.telegram
        if telegram_cfg.enabled:
            self.channels["telegram"] = TelegramChannel(telegram_cfg, self.bus)
            logger.info("Telegram channel enabled")
        self._validate_allow_from()

    def _validate_allow_from(self) -> None:
        for name, channel in self.channels.items():
            allow_from = getattr(channel.config, "allow_from", None)
            if allow_from == []:
                raise SystemExit(
                    f'Error: channel "{name}" dang bat nhung allow_from rong. '
                    'Dat ["*"] hoac khai bao danh sach user Telegram duoc phep dung.'
                )

    @property
    def enabled_channels(self) -> list[str]:
        return list(self.channels.keys())

    async def _start_channel(self, name: str, channel: BaseChannel) -> None:
        try:
            await channel.start()
        except Exception as exc:
            logger.error("Failed to start channel {}: {}", name, exc)

    async def start_all(self) -> None:
        if not self.channels:
            logger.warning("No channels enabled")
            return
        self._dispatch_task = asyncio.create_task(self._dispatch_outbound())
        tasks = [asyncio.create_task(self._start_channel(name, channel)) for name, channel in self.channels.items()]
        self._notify_restart_done_if_needed()
        await asyncio.gather(*tasks, return_exceptions=True)

    def _notify_restart_done_if_needed(self) -> None:
        notice = consume_restart_notice_from_env()
        if not notice:
            return
        target = self.channels.get(notice.channel)
        if target is None:
            return
        asyncio.create_task(self._send_restart_notice_when_ready(target, notice.chat_id, notice.started_at_raw))

    async def _send_restart_notice_when_ready(
        self,
        channel: BaseChannel,
        chat_id: str,
        started_at_raw: str,
    ) -> None:
        for _ in range(50):
            if getattr(channel, "_app", None) is not None:
                break
            await asyncio.sleep(0.2)

        if getattr(channel, "_app", None) is None:
            logger.warning("Restart notice dropped because channel was not ready")
            return

        await self._send_with_retry(
            channel,
            OutboundMessage(
                channel=channel.name,
                chat_id=chat_id,
                content=format_restart_completed_message(started_at_raw),
            ),
        )

    async def stop_all(self) -> None:
        if self._dispatch_task is not None:
            self._dispatch_task.cancel()
            try:
                await self._dispatch_task
            except asyncio.CancelledError:
                pass
        for name, channel in self.channels.items():
            try:
                await channel.stop()
                logger.info("Stopped {} channel", name)
            except Exception as exc:
                logger.error("Error stopping {}: {}", name, exc)

    async def _dispatch_outbound(self) -> None:
        pending: list[OutboundMessage] = []
        while True:
            try:
                if pending:
                    msg = pending.pop(0)
                else:
                    msg = await asyncio.wait_for(self.bus.consume_outbound(), timeout=1.0)

                if msg.metadata.get("_progress"):
                    if msg.metadata.get("_tool_hint") and not self.config.channels.send_tool_hints:
                        continue
                    if not msg.metadata.get("_tool_hint") and not self.config.channels.send_progress:
                        continue

                if msg.metadata.get("_stream_delta") and not msg.metadata.get("_stream_end"):
                    msg, extra_pending = self._coalesce_stream_deltas(msg)
                    pending.extend(extra_pending)

                channel = self.channels.get(msg.channel)
                if channel is None:
                    logger.warning("Unknown channel: {}", msg.channel)
                    continue
                await self._send_with_retry(channel, msg)
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break

    @staticmethod
    async def _send_once(channel: BaseChannel, msg: OutboundMessage) -> None:
        if msg.metadata.get("_stream_delta") or msg.metadata.get("_stream_end"):
            await channel.send_delta(msg.chat_id, msg.content, msg.metadata)
        elif not msg.metadata.get("_streamed"):
            await channel.send(msg)

    def _coalesce_stream_deltas(
        self,
        first_msg: OutboundMessage,
    ) -> tuple[OutboundMessage, list[OutboundMessage]]:
        target_key = (first_msg.channel, first_msg.chat_id)
        combined_content = first_msg.content
        final_metadata = dict(first_msg.metadata or {})
        non_matching: list[OutboundMessage] = []

        while True:
            try:
                next_msg = self.bus.outbound.get_nowait()
            except asyncio.QueueEmpty:
                break

            same_target = (next_msg.channel, next_msg.chat_id) == target_key
            is_delta = bool(next_msg.metadata and next_msg.metadata.get("_stream_delta"))
            is_end = bool(next_msg.metadata and next_msg.metadata.get("_stream_end"))

            if same_target and is_delta and not final_metadata.get("_stream_end"):
                combined_content += next_msg.content
                if is_end:
                    final_metadata["_stream_end"] = True
                    break
                continue

            non_matching.append(next_msg)
            break

        return (
            OutboundMessage(
                channel=first_msg.channel,
                chat_id=first_msg.chat_id,
                content=combined_content,
                metadata=final_metadata,
            ),
            non_matching,
        )

    async def _send_with_retry(self, channel: BaseChannel, msg: OutboundMessage) -> None:
        max_attempts = max(self.config.channels.send_max_retries, 1)
        delays = (1, 2, 4)
        for attempt in range(max_attempts):
            try:
                await self._send_once(channel, msg)
                return
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                if attempt >= max_attempts - 1:
                    logger.error("Send failed on {} after {} attempt(s): {}", channel.name, max_attempts, exc)
                    return
                delay = delays[min(attempt, len(delays) - 1)]
                logger.warning("Send failed on {} (attempt {}/{}), retry after {}s: {}", channel.name, attempt + 1, max_attempts, delay, exc)
                await asyncio.sleep(delay)
