"""Runtime paths cho low-vi-bot."""

from __future__ import annotations

from pathlib import Path

from nanobot.branding import select_runtime_dir
from nanobot.config.loader import get_config_path
from nanobot.utils.helpers import ensure_dir


def get_data_dir() -> Path:
    return ensure_dir(get_config_path().parent)


def get_runtime_subdir(name: str) -> Path:
    return ensure_dir(get_data_dir() / name)


def get_media_dir(channel: str | None = None) -> Path:
    base = get_runtime_subdir("media")
    return ensure_dir(base / channel) if channel else base


def get_logs_dir() -> Path:
    return get_runtime_subdir("logs")


def get_workspace_path(workspace: str | Path | None = None) -> Path:
    default = select_runtime_dir() / "workspace"
    target = Path(workspace).expanduser() if workspace is not None else default
    return ensure_dir(target)


def is_default_workspace(workspace: str | Path | None) -> bool:
    default = select_runtime_dir() / "workspace"
    current = Path(workspace).expanduser() if workspace is not None else default
    return current.resolve(strict=False) == default.resolve(strict=False)


def get_cli_history_path() -> Path:
    return select_runtime_dir() / "history" / "cli_history"


def get_legacy_sessions_dir() -> Path:
    return select_runtime_dir() / "sessions"
