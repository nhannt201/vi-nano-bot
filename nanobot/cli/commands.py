"""CLI toi gian cho low-vi-bot."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import typer
from loguru import logger
from rich.console import Console
from rich.markdown import Markdown
from rich.text import Text

from nanobot import __app_name__, __logo__, __version__

app = typer.Typer(
    name=__app_name__,
    context_settings={"help_option_names": ["-h", "--help"]},
    help="Telegram + Ollama bot toi gian cho model nho chay local va ho tro tools.",
    no_args_is_help=True,
)

console = Console()
EXIT_COMMANDS = {"exit", "quit", "/exit", "/quit", ":q"}


def version_callback(value: bool) -> None:
    if value:
        console.print(f"{__logo__} {__app_name__} v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="In version hien tai",
    ),
) -> None:
    pass


def _response_renderable(content: str, render_markdown: bool) -> Text | Markdown:
    if not render_markdown:
        return Text(content)
    return Markdown(content)


def _print_response(content: str, render_markdown: bool = True) -> None:
    console.print()
    console.print(f"[cyan]{__logo__} {__app_name__}[/cyan]")
    console.print(_response_renderable(content or "", render_markdown))
    console.print()


def _parse_allow_from(value: str | None) -> list[str]:
    if value is None:
        return []
    raw = value.strip()
    if not raw:
        return []
    if raw == "*":
        return ["*"]
    return [item.strip() for item in raw.split(",") if item.strip()]


def _load_runtime_config(config: str | None = None, workspace: str | None = None):
    from nanobot.config.loader import load_config, resolve_config_env_vars, set_config_path

    config_path = None
    if config:
        config_path = Path(config).expanduser().resolve()
        if not config_path.exists():
            console.print(f"[red]Khong tim thay config:[/red] {config_path}")
            raise typer.Exit(1)
        set_config_path(config_path)
        console.print(f"[dim]Dung config: {config_path}[/dim]")

    try:
        runtime_config = resolve_config_env_vars(load_config(config_path))
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1)

    if workspace:
        runtime_config.agents.defaults.workspace = workspace
    return runtime_config


def _make_provider(config: Any):
    from nanobot.providers.base import GenerationSettings
    from nanobot.providers.openai_compat_provider import OpenAICompatProvider
    from nanobot.providers.registry import find_by_name

    model = config.agents.defaults.model
    provider_name = config.get_provider_name(model)
    provider_config = config.get_provider(model)
    spec = find_by_name(provider_name)

    if provider_name == "custom" and not config.get_api_base(model):
        console.print("[red]Provider custom yeu cau providers.custom.api_base[/red]")
        raise typer.Exit(1)

    provider = OpenAICompatProvider(
        api_key=provider_config.api_key or None,
        api_base=config.get_api_base(model),
        default_model=model,
        extra_headers=provider_config.extra_headers,
        spec=spec,
    )
    defaults = config.agents.defaults
    provider.generation = GenerationSettings(
        temperature=defaults.temperature,
        max_tokens=defaults.max_tokens,
        reasoning_effort=defaults.reasoning_effort,
    )
    return provider


def _build_agent(runtime_config):
    from nanobot.agent.loop import AgentLoop
    from nanobot.bus.queue import MessageBus

    bus = MessageBus()
    provider = _make_provider(runtime_config)
    agent = AgentLoop(
        bus=bus,
        provider=provider,
        workspace=runtime_config.workspace_path,
        model=runtime_config.agents.defaults.model,
        max_iterations=runtime_config.agents.defaults.max_tool_iterations,
        context_window_tokens=runtime_config.agents.defaults.context_window_tokens,
        context_block_limit=runtime_config.agents.defaults.context_block_limit,
        max_tool_result_chars=runtime_config.agents.defaults.max_tool_result_chars,
        provider_retry_mode=runtime_config.agents.defaults.provider_retry_mode,
        exec_config=runtime_config.tools.exec,
        restrict_to_workspace=runtime_config.tools.restrict_to_workspace,
        channels_config=runtime_config.channels,
        timezone=runtime_config.agents.defaults.timezone,
        history_max_messages=runtime_config.agents.defaults.history_max_messages,
        disabled_skills=runtime_config.agents.defaults.disabled_skills,
    )
    return bus, agent


@app.command("init")
def init_command(
    config: str | None = typer.Option(None, "--config", "-c", help="Duong dan file config"),
    workspace: str | None = typer.Option(None, "--workspace", "-w", help="Thu muc workspace"),
    model: str | None = typer.Option(None, "--model", "-m", help="Model mac dinh"),
    provider: str = typer.Option("ollama", "--provider", help="ollama hoac custom"),
    ollama_base: str | None = typer.Option(None, "--ollama-base", help="Base URL cho Ollama"),
    custom_base: str | None = typer.Option(None, "--custom-base", help="Base URL OpenAI-compatible custom"),
    telegram_token: str | None = typer.Option(None, "--telegram-token", help="Token Telegram bot"),
    allow_from: str | None = typer.Option("*", "--allow-from", help="Danh sach user Telegram duoc phep, cach nhau boi dau phay hoac '*'"),
) -> None:
    """Khoi tao config va workspace cho fork toi gian."""

    from nanobot.config.loader import get_config_path, load_config, save_config, set_config_path
    from nanobot.config.paths import get_workspace_path
    from nanobot.config.schema import Config
    from nanobot.utils.helpers import sync_workspace_templates

    config_path = Path(config).expanduser().resolve() if config else get_config_path()
    set_config_path(config_path)

    cfg = load_config(config_path) if config_path.exists() else Config()
    if workspace:
        cfg.agents.defaults.workspace = workspace
    if model:
        cfg.agents.defaults.model = model
    if provider in {"ollama", "custom"}:
        cfg.agents.defaults.provider = provider
    else:
        console.print("[red]Provider chi ho tro 'ollama' hoac 'custom'[/red]")
        raise typer.Exit(1)

    if ollama_base:
        cfg.providers.ollama.api_base = ollama_base
    if custom_base:
        cfg.providers.custom.api_base = custom_base
    if telegram_token:
        cfg.channels.telegram.token = telegram_token
    elif not cfg.channels.telegram.token:
        cfg.channels.telegram.token = "${TELEGRAM_BOT_TOKEN}"

    parsed_allow_from = _parse_allow_from(allow_from)
    if parsed_allow_from:
        cfg.channels.telegram.allow_from = parsed_allow_from
    elif not cfg.channels.telegram.allow_from:
        cfg.channels.telegram.allow_from = ["*"]

    cfg.channels.telegram.enabled = True
    save_config(cfg, config_path)

    workspace_path = get_workspace_path(cfg.workspace_path)
    sync_workspace_templates(workspace_path)

    console.print(f"[green]Da tao/cap nhat config:[/green] {config_path}")
    console.print(f"[green]Workspace:[/green] {workspace_path}")
    console.print(f"[green]Provider:[/green] {cfg.agents.defaults.provider}")
    console.print(f"[green]Model:[/green] {cfg.agents.defaults.model}")
    console.print()
    console.print("Buoc tiep theo:")
    console.print("1. Chay 'ollama serve' va tai model neu dung Ollama.")
    console.print("2. Dat bien TELEGRAM_BOT_TOKEN neu ban dang dung placeholder trong config.")
    console.print(f"3. Chay '{__app_name__} gateway' de bat Telegram bot.")


@app.command()
def gateway(
    config: str | None = typer.Option(None, "--config", "-c", help="File config"),
    workspace: str | None = typer.Option(None, "--workspace", "-w", help="Workspace override"),
    verbose: bool = typer.Option(False, "--verbose", help="Bat runtime log"),
) -> None:
    """Chay Telegram bot bang long polling."""

    from nanobot.channels.manager import ChannelManager
    from nanobot.utils.helpers import sync_workspace_templates

    if verbose:
        logger.enable("nanobot")
    else:
        logger.disable("nanobot")

    runtime_config = _load_runtime_config(config, workspace)
    sync_workspace_templates(runtime_config.workspace_path)
    bus, agent = _build_agent(runtime_config)
    channels = ChannelManager(runtime_config, bus)

    if not channels.enabled_channels:
        console.print("[red]Khong co channel nao duoc bat. Hay kiem tra channels.telegram.enabled[/red]")
        raise typer.Exit(1)

    console.print(f"{__logo__} {__app_name__}")
    console.print(f"  [cyan]Model[/cyan]: {runtime_config.agents.defaults.model}")
    console.print(f"  [cyan]Provider[/cyan]: {runtime_config.get_provider_name()}")
    console.print(f"  [cyan]Workspace[/cyan]: {runtime_config.workspace_path}")
    console.print(f"  [cyan]Channels[/cyan]: {', '.join(channels.enabled_channels)}")
    console.print()

    async def _run() -> None:
        try:
            await asyncio.gather(agent.run(), channels.start_all())
        except KeyboardInterrupt:
            console.print(f"\nDang dung {__app_name__}...")
        finally:
            agent.stop()
            await agent.close_mcp()
            await channels.stop_all()

    asyncio.run(_run())


@app.command()
def chat(
    message: str | None = typer.Option(None, "--message", "-m", help="Gui mot message duy nhat"),
    session: str = typer.Option("cli:direct", "--session", "-s", help="Session ID"),
    config: str | None = typer.Option(None, "--config", "-c", help="File config"),
    workspace: str | None = typer.Option(None, "--workspace", "-w", help="Workspace override"),
    markdown: bool = typer.Option(True, "--markdown/--no-markdown", help="Render Markdown o terminal"),
    verbose: bool = typer.Option(False, "--verbose", help="Bat runtime log"),
) -> None:
    """Chat truc tiep voi agent de test prompt va tool loop."""

    from nanobot.cli.stream import StreamRenderer
    from nanobot.utils.restart import (
        consume_restart_notice_from_env,
        format_restart_completed_message,
        should_show_cli_restart_notice,
    )
    from nanobot.utils.helpers import sync_workspace_templates

    if verbose:
        logger.enable("nanobot")
    else:
        logger.disable("nanobot")

    runtime_config = _load_runtime_config(config, workspace)
    sync_workspace_templates(runtime_config.workspace_path)
    _, agent = _build_agent(runtime_config)

    restart_notice = consume_restart_notice_from_env()
    if restart_notice and should_show_cli_restart_notice(restart_notice, session):
        _print_response(
            format_restart_completed_message(restart_notice.started_at_raw),
            render_markdown=False,
        )

    async def _run_once(user_message: str) -> None:
        renderer = StreamRenderer(render_markdown=markdown)

        async def _progress(content: str, *, tool_hint: bool = False) -> None:
            if tool_hint:
                console.print(f"  [dim]{content}[/dim]")

        response = await agent.process_direct(
            user_message,
            session_key=session,
            on_progress=_progress,
            on_stream=renderer.on_delta,
            on_stream_end=renderer.on_end,
        )
        if not renderer.streamed:
            await renderer.close()
            _print_response(response.content if response else "", render_markdown=markdown)

    if message:
        asyncio.run(_run_once(message))
        return

    console.print(f"{__logo__} {__app_name__} interactive mode")
    console.print("Nhap 'exit' de thoat.\n")
    while True:
        try:
            user_input = input("ban> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print()
            break
        if not user_input:
            continue
        if user_input.lower() in EXIT_COMMANDS:
            break
        asyncio.run(_run_once(user_input))


@app.command("show-config")
def show_config(
    config: str | None = typer.Option(None, "--config", "-c", help="File config"),
    workspace: str | None = typer.Option(None, "--workspace", "-w", help="Workspace override"),
) -> None:
    """In cau hinh da resolve de debug nhanh."""

    runtime_config = _load_runtime_config(config, workspace)
    console.print_json(json.dumps(runtime_config.model_dump(by_alias=True), ensure_ascii=False))
